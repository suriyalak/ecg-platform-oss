# ECG Data Platform (OSS Stack)

Open-source end-to-end data engineering, analytics, machine learning, and AI agent platform for the **PTB-XL** 12-lead ECG dataset (Wagner et al., 2020 — CC BY 4.0).

## Local Development Stack
- **WSL2 (Ubuntu 24.04)** + **Python 3.12** (`uv` virtual environment)
- **PostgreSQL 16** (Warehouse: `raw`, `staging`, `marts`, `ml`, `stream`, `ops`)
- **MinIO** (S3-compatible object storage for raw/processed ECG signals and MLflow artifacts)
- **Orchestration, Streaming, BI & MLOps:** Apache Airflow 3, Apache Kafka 4, dbt Core, Metabase, Grafana, MLflow
- **Local LLM & Agent:** Ollama (`qwen3:4b`), Google ADK, MCP Toolbox

## Quick Start (Week 1 Core Stack)
```bash
# Start PostgreSQL and MinIO
docker compose --profile core up -d

# Check container health
docker compose ps

# Stop services without deleting volumes
docker compose stop
