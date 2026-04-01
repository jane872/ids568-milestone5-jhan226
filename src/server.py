from fastapi import FastAPI
from pydantic import BaseModel
from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
from src.batching import DynamicBatcher
from src.caching import cache
from src.config import model_config, server_config

app = FastAPI(title="LLM Inference Optimization API")

# 加载模型
tokenizer = AutoTokenizer.from_pretrained(model_config.model_name)
model = AutoModelForCausalLM.from_pretrained(model_config.model_name)
generator = pipeline(
    "text-generation",
    model=model,
    tokenizer=tokenizer,
    device=model_config.device,
    max_new_tokens=model_config.max_new_tokens
)

def sync_infer(prompts: list[str]) -> list[str]:
    outputs = generator(prompts)
    return [out[0]["generated_text"] for out in outputs]

# 初始化批处理器
batcher = DynamicBatcher(inference_func=sync_infer)

# FastAPI 启动事件：自动启动 batcher
@app.on_event("startup")
async def startup_event():
    await batcher.start()

# 请求体
class InferenceInput(BaseModel):
    prompt: str
    temperature: float = 0.7
    max_tokens: int = 64

@app.post("/infer")
async def infer(input: InferenceInput):
    model_params = {
        "temperature": input.temperature,
        "max_tokens": input.max_tokens,
        "model": model_config.model_name
    }
    cached = await cache.get(input.prompt, model_params)
    if cached:
        return {"result": cached, "cached": True}
    result = await batcher.enqueue(input.prompt)
    await cache.set(input.prompt, model_params, result)
    return {"result": result, "cached": False}

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/cache/clear")
async def clear_cache():
    await cache.clear()
    return {"message": "cache cleared"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.server:app",
        host=server_config.host,
        port=server_config.port,
        log_level=server_config.log_level,
        reload=False
    )