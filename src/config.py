from pydantic import BaseModel

class BatchConfig(BaseModel):
    max_batch_size: int = 8
    batch_timeout_ms: int = 50
    enable_dynamic_batching: bool = True

class CacheConfig(BaseModel):
    enabled: bool = True
    ttl_seconds: int = 300
    max_entries: int = 1000
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0

class ModelConfig(BaseModel):
    model_name: str = "distilgpt2"
    device: str = "cpu"
    max_new_tokens: int = 64

class ServerConfig(BaseModel):
    host: str = "0.0.0.0"
    port: int = 8000
    log_level: str = "info"

batch_config = BatchConfig()
cache_config = CacheConfig()
model_config = ModelConfig()
server_config = ServerConfig()