import asyncio
import json
import logging
import uuid

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.queue_manager import Job, mq
from app.workers import (
    PlannerWorker,
    RetrieverWorker,
    AnalyzerWorker,
    WriterWorker,
    worker_loop,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Agentic AI System")


class UserRequest(BaseModel):
    query: str


@app.on_event("startup")
async def startup_event() -> None:
    await mq.connect()

    asyncio.create_task(
        worker_loop("planner-worker", "queue:plan", PlannerWorker())
    )
    asyncio.create_task(
        worker_loop("retriever-worker", "queue:retrieve", RetrieverWorker())
    )
    asyncio.create_task(
        worker_loop("analyzer-worker", "queue:analyze", AnalyzerWorker())
    )
    asyncio.create_task(
        worker_loop("writer-worker", "queue:write", WriterWorker())
    )

    logger.info("workers started")


@app.get("/")
async def root():
    return {"message": "Agentic AI system is running"}


@app.post("/task")
async def create_task(request: UserRequest):
    task_id = str(uuid.uuid4())

    job = Job(
        task_id=task_id,
        step="plan",
        payload={"query": request.query},
    )

    await mq.push_job("queue:plan", job)

    return {
        "task_id": task_id,
        "status": "queued",
        "stream_url": f"http://127.0.0.1:8000/stream/{task_id}",
    }



@app.get("/stream/{task_id}")
async def stream_task(task_id: str):
    async def event_generator():
        channel = f"stream:{task_id}"
        history_key = f"history:{channel}"

        # 1. pehle jo old events hain unko replay karo
        history = await mq.redis.lrange(history_key, 0, -1)
        for raw in history:
            data = json.loads(raw)

            if data.get("type") == "token":
                yield f"data: {json.dumps(data)}\n\n"
            elif data.get("type") == "progress":
                yield f"event: progress\ndata: {json.dumps(data)}\n\n"
            elif data.get("type") == "status":
                yield f"event: status\ndata: {json.dumps(data)}\n\n"
            elif data.get("type") == "error":
                yield f"event: error\ndata: {json.dumps(data)}\n\n"
                return
            elif data.get("type") == "done":
                yield f"event: done\ndata: {json.dumps(data)}\n\n"
                return

        # 2. ab live stream suno
        pubsub = mq.redis.pubsub()
        await pubsub.subscribe(channel)

        try:
            while True:
                message = await pubsub.get_message(
                    ignore_subscribe_messages=True,
                    timeout=5.0,
                )

                if not message:
                    # heartbeat taaki browser/curl blank na lage
                    yield ": keep-alive\n\n"
                    await asyncio.sleep(0.5)
                    continue

                data = json.loads(message["data"])

                if data.get("type") == "token":
                    yield f"data: {json.dumps(data)}\n\n"
                elif data.get("type") == "progress":
                    yield f"event: progress\ndata: {json.dumps(data)}\n\n"
                elif data.get("type") == "status":
                    yield f"event: status\ndata: {json.dumps(data)}\n\n"
                elif data.get("type") == "error":
                    yield f"event: error\ndata: {json.dumps(data)}\n\n"
                    break
                elif data.get("type") == "done":
                    yield f"event: done\ndata: {json.dumps(data)}\n\n"
                    break

        finally:
            await pubsub.unsubscribe(channel)
            await pubsub.close()

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )
