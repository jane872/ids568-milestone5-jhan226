# Milestone 5: LLM Inference Optimization with Batching and Caching
MLOps Course Module 6 - Production-ready LLM inference server with dynamic batching and intelligent caching.

## Project Overview
This implementation provides a FastAPI-based LLM inference server with:
- **Dynamic Hybrid Batching**: Fixed size + timeout-based batching (configurable)
- **Intelligent Caching**: Redis/in-memory cache with TTL, LRU eviction, and PII-free hash keys
- **Full Benchmarking**: Single/batched request, cold/warm cache, multi-load level performance testing
- **Governance Compliance**: No plaintext user identifiers, configurable data retention, GDPR-aligned design

## Project Structure
See the official Milestone 5 documentation for the required directory structure. All files are placed at the root level as specified.

## Prerequisites
1. Python 3.9+
2. GPU with CUDA 11.8+ (recommended for LLM inference; CPU supported for testing)
3. Redis server (optional, for production cache; in-memory cache for development)
4. 16GB+ RAM (32GB+ recommended for larger models)


## Features
- Dynamic request batching (size + timeout hybrid)
- Secure Redis caching (SHA256 hash, TTL, max entries)
- Privacy-compliant (no user ID stored)
- FastAPI production server
- Reproducible benchmark suite

## Setup
1. Install dependencies:
```bash
pip install -r requirements.txt


## Quick Start
### 1. Clone the Repository
```bash
git clone https://github.com/jane872/UIC/tree/main/UIC-ids568-milestone5
cd UIC-ids568-milestone5


