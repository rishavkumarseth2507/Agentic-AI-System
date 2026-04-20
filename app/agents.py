import asyncio
from typing import AsyncGenerator, List


class PlannerAgent:
    async def build_plan(self, query: str) -> List[str]:
        text = query.lower()

        if any(word in text for word in ["analyze", "analysis", "report", "trend"]):
            return ["retrieve", "analyze", "write"]

        return ["retrieve", "write"]


class RetrieverAgent:
    async def run(self, payload: dict) -> AsyncGenerator[dict, None]:
        total_items = 20
        batch_size = 5
        collected = []

        for start in range(0, total_items, batch_size):
            await asyncio.sleep(0.5)

            end = min(start + batch_size, total_items)
            collected.append(f"items_{start}_{end}")

            yield {
                "type": "progress",
                "agent": "retriever",
                "progress": int((end / total_items) * 100),
                "message": f"retrieved batch {start // batch_size + 1}",
            }

        payload["context"] = collected


class AnalyzerAgent:
    async def run(self, payload: dict) -> AsyncGenerator[dict, None]:
        await asyncio.sleep(1.0)

        context = payload.get("context", [])
        payload["analysis"] = (
            f"Processed {len(context)} context chunks. "
            f"The result suggests a generally positive trend."
        )

        yield {
            "type": "progress",
            "agent": "analyzer",
            "progress": 100,
            "message": "analysis completed",
        }


class WriterAgent:
    async def run(self, payload: dict) -> AsyncGenerator[dict, None]:
        query = payload.get("query", "")
        analysis = payload.get("analysis", "No analysis available.")

        text = (
            f"Report for: {query}. "
            f"{analysis} "
            f"This output was generated through a multi-step agent pipeline."
        )

        for word in text.split():
            await asyncio.sleep(0.08)
            yield {
                "type": "token",
                "content": word + " ",
            }