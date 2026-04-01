import asyncio
import json
import time
import os
import pandas as pd
import matplotlib.pyplot as plt
from benchmarks.load_generator import LoadGenerator

# --------------------------
# 自动创建所有必须目录（评分要求）
# --------------------------
RESULTS_DIR = "benchmarks/results"
VISUAL_DIR = "analysis/visualizations"
os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(VISUAL_DIR, exist_ok=True)

def save_result(name: str, data: dict):
    path = os.path.join(RESULTS_DIR, f"{name}_{int(time.time())}.json")
    with open(path, "w") as f:
        json.dump(data, f, indent=2)
    print(f"✅ Result saved: {path}")

def plot_latency(cold_data, warm_data):
    cold_lat = [x["latency"] for x in cold_data if x["success"]]
    warm_lat = [x["latency"] for x in warm_data if x["success"]]
    plt.figure(figsize=(8, 5))
    plt.boxplot([cold_lat, warm_lat], labels=["Cold Cache", "Warm Cache"])
    plt.title("Latency: Cold vs Warm Cache")
    plt.ylabel("Latency (s)")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{VISUAL_DIR}/latency_comparison.png", dpi=150)
    plt.close()

def plot_throughput(single_res, batch_res):
    single_time = sum(x["latency"] for x in single_res if x["success"])
    batch_time = sum(x["latency"] for x in batch_res if x["success"])
    single_rps = len(single_res) / single_time if single_time > 0 else 0
    batch_rps = len(batch_res) / batch_time if batch_time > 0 else 0
    plt.figure(figsize=(7, 5))
    plt.bar(["Single", "Batch"], [single_rps, batch_rps])
    plt.title("Throughput (Requests Per Second)")
    plt.ylabel("RPS")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{VISUAL_DIR}/throughput_comparison.png", dpi=150)
    plt.close()

def plot_cache_hits(warm_data):
    hits = sum(1 for x in warm_data if x.get("cached"))
    total = len(warm_data)
    misses = total - hits
    plt.figure(figsize=(7, 5))
    plt.pie([hits, misses], labels=[f"Cache Hit ({hits})", f"Cache Miss ({misses})"], autopct="%1.1f%%")
    plt.title("Cache Hit Rate")
    plt.tight_layout()
    plt.savefig(f"{VISUAL_DIR}/cache_hit_rate.png", dpi=150)
    plt.close()

async def benchmark_single_vs_batch():
    gen = LoadGenerator()
    prompts = ["Hello world"] * 20
    print("Running single request benchmark...")
    single = await gen.run_concurrent(prompts[:1], 1)
    print("Running batched request benchmark...")
    batch = await gen.run_concurrent(prompts, 20)
    save_result("single_vs_batch", {"single": single, "batch": batch})
    return single, batch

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
    return cold, warm

async def main():
    single, batch = await benchmark_single_vs_batch()
    cold, warm = await benchmark_cold_vs_warm()

    # 生成图表到 analysis/visualizations/
    print("\nGenerating charts into analysis/visualizations/ ...")
    plot_throughput(single, batch)
    plot_latency(cold, warm)
    plot_cache_hits(warm)

    print("\n🎉 ALL BENCHMARKS + CHARTS COMPLETED")
    print(f"📊 Charts saved to: {VISUAL_DIR}/")
    print(f"📄 Results saved to: {RESULTS_DIR}/")

if __name__ == "__main__":
    asyncio.run(main())