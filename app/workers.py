import asyncio
import logging
from typing import AsyncGenerator

from app.queue_manager import Job, mq
from app.agents import PlannerAgent, RetrieverAgent, AnalyzerAgent, WriterAgent

logger = logging.getLogger(__name__)


class WorkerBase:
    max_retries = 3

    async def process(self, job: Job) -> None:
        try:
            async for event in self.handle(job):
                await mq.send_event(f"stream:{job.task_id}", event)

            await self.after_success(job)

        except Exception as exc:
            job.retries += 1

            if job.retries >= self.max_retries:
                await mq.push_dead_letter(job, str(exc))
                await mq.send_event(
                    f"stream:{job.task_id}",
                    {
                        "type": "error",
                        "message": str(exc),
                    },
                )
                return

            wait_time = 2 ** job.retries
            logger.warning(
                "retrying step=%s task_id=%s after %ss",
                job.step,
                job.task_id,
                wait_time,
            )
            await asyncio.sleep(wait_time)
            await mq.push_job(f"queue:{job.step}", job)

    async def handle(self, job: Job) -> AsyncGenerator[dict, None]:
        raise NotImplementedError

    async def after_success(self, job: Job) -> None:
        raise NotImplementedError


class PlannerWorker(WorkerBase):
    def __init__(self) -> None:
        self.agent = PlannerAgent()

    async def handle(self, job: Job) -> AsyncGenerator[dict, None]:
        query = job.payload.get("query", "")

        await mq.send_event(
            f"stream:{job.task_id}",
            {
                "type": "status",
                "agent": "planner",
                "message": "building plan",
            },
        )

        plan = await self.agent.build_plan(query)
        job.payload["plan"] = plan

        yield {
            "type": "progress",
            "agent": "planner",
            "progress": 100,
            "message": f"plan created: {' -> '.join(plan)}",
        }

    async def after_success(self, job: Job) -> None:
        plan = job.payload.get("plan", [])

        if not plan:
            await mq.send_event(
                f"stream:{job.task_id}",
                {
                    "type": "error",
                    "message": "planner returned an empty plan",
                },
            )
            return

        first_step = plan[0]
        next_job = Job(
            task_id=job.task_id,
            step=first_step,
            payload=job.payload,
        )
        await mq.push_job(f"queue:{first_step}", next_job)


class RetrieverWorker(WorkerBase):
    def __init__(self) -> None:
        self.agent = RetrieverAgent()

    async def handle(self, job: Job) -> AsyncGenerator[dict, None]:
        async for event in self.agent.run(job.payload):
            yield event

    async def after_success(self, job: Job) -> None:
        plan = job.payload.get("plan", [])

        next_step = "write"
        if "analyze" in plan:
            next_step = "analyze"

        next_job = Job(
            task_id=job.task_id,
            step=next_step,
            payload=job.payload,
        )
        await mq.push_job(f"queue:{next_step}", next_job)


class AnalyzerWorker(WorkerBase):
    def __init__(self) -> None:
        self.agent = AnalyzerAgent()

    async def handle(self, job: Job) -> AsyncGenerator[dict, None]:
        async for event in self.agent.run(job.payload):
            yield event

    async def after_success(self, job: Job) -> None:
        next_job = Job(
            task_id=job.task_id,
            step="write",
            payload=job.payload,
        )
        await mq.push_job("queue:write", next_job)


class WriterWorker(WorkerBase):
    def __init__(self) -> None:
        self.agent = WriterAgent()

    async def handle(self, job: Job) -> AsyncGenerator[dict, None]:
        async for event in self.agent.run(job.payload):
            yield event

    async def after_success(self, job: Job) -> None:
        await mq.send_event(
            f"stream:{job.task_id}",
            {
                "type": "done",
                "message": "task completed",
            },
        )


async def worker_loop(worker_name: str, queue_name: str, worker: WorkerBase) -> None:
    await mq.connect()
    logger.info("%s listening on %s", worker_name, queue_name)

    while True:
        job = await mq.get_job(queue_name)

        if job is None:
            await asyncio.sleep(0.5)
            continue

        logger.info("%s picked task_id=%s", worker_name, job.task_id)
        await worker.process(job)