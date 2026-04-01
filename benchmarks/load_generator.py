import asyncio
import aiohttp
import time
from typing import List, Dict

class LoadGenerator:
    def __init__(self, url: str = "http://localhost:8000/infer"):
        self.url = url

    async def send_request(self, session: aiohttp.ClientSession, prompt: str) -> Dict:
        start = time.time()
        try:
            async with session.post(self.url, json={"prompt": prompt}) as resp:
                data = await resp.json()
                return {
                    "latency": time.time() - start,
                    "cached": data.get("cached", False),
                    "success": True
                }
        except Exception as e:
            return {
                "latency": time.time() - start,
                "success": False,
                "error": str(e)
            }

    async def run_concurrent(self, prompts: List[str], concurrency: int) -> List[Dict]:
        connector = aiohttp.TCPConnector(limit=concurrency)
        async with aiohttp.ClientSession(connector=connector) as session:
            tasks = [self.send_request(session, p) for p in prompts]
            return await asyncio.gather(*tasks)