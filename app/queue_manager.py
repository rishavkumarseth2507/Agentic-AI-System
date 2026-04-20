import json
import time
import logging
import os
from dataclasses import dataclass, asdict
from typing import Any, Dict, Optional

from redis import asyncio as aioredis

logger = logging.getLogger(__name__)

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")


@dataclass
class Job:
    task_id: str
    step: str
    payload: Dict[str, Any]
    retries: int = 0


class QueueManager:
    def __init__(self) -> None:
        self.redis = None

    async def connect(self) -> None:
        if self.redis is None:
            self.redis = await aioredis.from_url(
                REDIS_URL,
                decode_responses=True,
            )

    async def push_job(self, queue_name: str, job: Job) -> None:
        await self.redis.rpush(queue_name, json.dumps(asdict(job)))
        logger.info("job pushed to %s", queue_name)

    async def get_job(self, queue_name: str) -> Optional[Job]:
        item = await self.redis.blpop(queue_name, timeout=30)

        if not item:
            return None

        _, raw = item
        return Job(**json.loads(raw))

    async def send_event(self, channel: str, data: dict) -> None:
        raw = json.dumps(data)

        # real-time subscribers ke liye
        await self.redis.publish(channel, raw)

        # late subscribers ke liye history store karo
        history_key = f"history:{channel}"
        await self.redis.rpush(history_key, raw)
        await self.redis.expire(history_key, 3600)  # 1 hour



    async def push_dead_letter(self, job: Job, error: str) -> None:
        failed_data = {
            **asdict(job),
            "error": error,
            "failed_at": time.time(),
        }
        await self.redis.rpush("dlq", json.dumps(failed_data))
        logger.error("job %s moved to dlq: %s", job.task_id, error)


mq = QueueManager()