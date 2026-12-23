# Performance Benchmark

Hardware: MacBook Air M1, 8 GB unified memory.
Generation model: Qwen2.5-Coder 3B via Ollama.
Dataset: 25 development questions, processed sequentially.

| Request type | Count | Median (s) | Maximum (s) |
|---|---:|---:|---:|
| Exact reference | 5 | 0.025 | 0.074 |
| Generated answer | 8 | 8.0175 | 9.928 |
| Refusal | 12 | 0.2195 | 6.068 |

Overall median: 0.241 seconds.

Measurements cover the local Python pipeline, not HTTP latency.
Cold and warm executions were not separated.
The dataset is small and does not represent concurrent load.
## Containerized API Benchmark

Three sequential repetitions per request type.

| Request type | Median latency (s) |
|---|---:|
| Exact reference | 0.035 |
| Generated answer | 6.592 |
| Nonexistent reference refusal | 0.015 |

All nine HTTP requests completed with expected refusal decisions.

## Resource Usage

- CPU-only Docker image disk usage: 1.64 GB
- API container memory: 519.4 MiB
- PostgreSQL container memory: 68.3 MiB
- Combined container memory: 587.7 MiB

Memory was measured after inference, not at peak load.
Host Ollama memory and Docker VM overhead are excluded.