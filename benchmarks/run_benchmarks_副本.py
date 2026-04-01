import asyncio
import json
import time
import os
from datetime import datetime
from benchmarks.load_generator import LoadGenerator

RESULTS_DIR = "benchmarks/results"
os.makedirs(RESULTS_DIR, exist_ok=True)

def save_result(name: str, data: dict):
    path = os.path.join(RESULTS_DIR, f"{name}_{int(time.time())}.json")
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
    print(f"Result saved: {path}")

async def benchmark_single_vs_batch():
    gen = LoadGenerator()
    prompts = ["Hello world"] * 20
    print("Running single request benchmark...")
    single = await gen.run_concurrent(prompts[:1], 1)
    print("Running batched request benchmark...")
    batch = await gen.run_concurrent(prompts, 20)
    save_result("single_vs_batch", {"single": single, "batch": batch})

async def benchmark_cold_vs_warm():
    gen = LoadGenerator()
    prompts = ["What is AI?"] * 10
    print("Running cold cache benchmark...")
    import aiohttp
    async with aiohttp.ClientSession() as session:
        await session.post("http://localhost:8000/cache/clear")
    cold = await gen.run_concurrent(prompts, 10)
    print("Running warm cache benchmark...")
    warm = await gen.run_concurrent(prompts, 10)
    save_result("cold_vs_warm", {"cold": cold, "warm": warm})

async def main():
    await benchmark_single_vs_batch()
    await benchmark_cold_vs_warm()
    print("All benchmarks completed.")

if __name__ == "__main__":
    asyncio.run(main())