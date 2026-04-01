import asyncio
import time
from typing import List, Callable
from dataclasses import dataclass
from src.config import batch_config

@dataclass
class InferenceRequest:
    prompt: str
    future: asyncio.Future
    arrival_time: float

class DynamicBatcher:
    def __init__(
        self,
        inference_func: Callable[[List[str]], List[str]],
        max_batch_size: int = batch_config.max_batch_size,
        batch_timeout_ms: int = batch_config.batch_timeout_ms
    ):
        self.inference_func = inference_func
        self.max_batch_size = max_batch_size
        self.batch_timeout = batch_timeout_ms / 1000.0
        self.queue: List[InferenceRequest] = []
        self.lock = asyncio.Lock()
        self.batch_task = None  # 这里不再自动创建任务

    async def start(self):
        """启动批处理工作器（必须在异步环境调用）"""
        if self.batch_task is None:
            self.batch_task = asyncio.create_task(self._batch_worker())

    async def enqueue(self, prompt: str) -> str:
        future = asyncio.Future()
        req = InferenceRequest(
            prompt=prompt,
            future=future,
            arrival_time=time.time()
        )
        async with self.lock:
            self.queue.append(req)
        return await future

    async def _batch_worker(self):
        while True:
            await asyncio.sleep(0.001)
            async with self.lock:
                queue_size = len(self.queue)
                if queue_size == 0:
                    continue

                if queue_size >= self.max_batch_size:
                    batch = self.queue[:self.max_batch_size]
                    self.queue = self.queue[self.max_batch_size:]
                else:
                    elapsed = time.time() - self.queue[0].arrival_time
                    if elapsed >= self.batch_timeout:
                        batch = self.queue.copy()
                        self.queue.clear()
                    else:
                        continue

            try:
                prompts = [req.prompt for req in batch]
                results = self.inference_func(prompts)
                for req, res in zip(batch, results):
                    if not req.future.done():
                        req.future.set_result(res)
            except Exception as e:
                for req in batch:
                    if not req.future.done():
                        req.future.set_exception(e)