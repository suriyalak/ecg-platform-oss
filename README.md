# ECG Data Agent — Open-Source Stack (one laptop)

Target machine: Windows 11, Ryzen 7 3750H, 16 GB RAM, GTX 1650 4 GB, WSL2 + Docker Desktop.
Everything below is open source (OSI licences). Nothing is billed.

| Layer | GCP (original plan) | Open-source replacement | Licence | Runs where |
|---|---|---|---|---|
| Object storage | Cloud Storage | MinIO (S3 API) | AGPL-3.0 | container (core) |
| Warehouse | BigQuery | PostgreSQL 16 (+ DuckDB for local analysis) | PostgreSQL / MIT | container (core) |
| Transform | Dataform | dbt Core (dbt-postgres) | Apache-2.0 | inside Airflow container / local venv |
| Orchestration | Cloud Composer | Apache Airflow 3 (standalone, LocalExecutor) | Apache-2.0 | container (orchestration) |
| Messaging | Pub/Sub | Apache Kafka 4 (KRaft, 1 node) | Apache-2.0 | container (streaming) |
| Stream processing | Dataflow (Beam) | Python consumer first, then Bytewax (windows) | Apache-2.0 | local venv |
| Batch jobs | Cloud Run Jobs | Docker containers scheduled by Airflow | — | container |
| Data quality / catalog | Dataplex | dbt tests + Great Expectations; dbt docs for lineage | Apache-2.0 | local venv |
| ML training | BigQuery ML | scikit-learn, XGBoost, PyTorch (GPU for 1D CNN) | BSD / Apache-2.0 | local venv |
| Experiment tracking / registry | Vertex AI Model Registry | MLflow | Apache-2.0 | container (ml) |
| LLM | Gemini | Qwen3 4B via Ollama (GPU) | Apache-2.0 (weights) / MIT (Ollama) | Windows host |
| Agent framework | ADK + Agent Runtime | ADK (same) + LiteLLM → Ollama; served with `adk api_server` in Docker | Apache-2.0 | local venv / container |
| Agent tools | BigQueryToolset / MCP Toolbox | MCP Toolbox for Databases (postgres source) | Apache-2.0 | local binary |
| Dashboards | Looker Studio | Metabase | AGPL-3.0 | container (bi) |
| Monitoring | Cloud Monitoring | Grafana (OSS) + SQL drift checks in Airflow | AGPL-3.0 | container (bi) |
| IaC | Terraform | docker-compose.yml (and OpenTofu if a cloud is ever added — Terraform itself is BSL, not OSS) | MPL-2.0 | — |
| Drift / eval | — | Evidently, ADK eval | Apache-2.0 | local venv |

## 1. One-time setup (week 1)

1. Save `wslconfig.example` as `C:\Users\<you>\.wslconfig`, then `wsl --shutdown` (PowerShell).
2. Install Docker Desktop → Settings → Resources → WSL integration → enable Ubuntu.
3. Install Ollama for Windows, then in PowerShell: `ollama pull qwen3:4b` and `ollama ps` (PROCESSOR must say 100% GPU).
4. In Ubuntu: `git clone <repo> && cd ecg-platform-oss && cp .env.example .env` (edit passwords).
5. `docker compose --profile core up -d` → Postgres on :5432, MinIO console on :9001.

## 2. What to start each week

| Weeks | Command |
|---|---|
| 1–4 Foundations | `docker compose --profile core up -d` |
| 5–6 dbt + Airflow | `docker compose --profile core --profile orchestration up -d` → Airflow UI :8080 |
| 7 Streaming | add `--profile streaming` → Kafka on localhost:29092 |
| 8 Quality, BI | add `--profile bi` → Metabase :3000, Grafana :3001 |
| 10–11 Modeling | add `--profile ml` → MLflow :5000 |
| 12–13 Agent | `./toolbox --config agent/tools.yaml` then `adk web` (Ollama running on Windows) |
| 14–16 MLOps, UAT | all profiles as needed; stop what you are not using: `docker compose stop metabase` |

Rule of thumb: keep total container memory under ~6 GB (`docker stats`). Stop profiles you are not using that week.

## 3. Python environment (WSL2)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -U pip
pip install pandas numpy matplotlib scikit-learn xgboost wfdb neurokit2 duckdb \
            psycopg[binary] sqlalchemy boto3 minio \
            dbt-postgres great-expectations mlflow evidently \
            confluent-kafka bytewax \
            google-adk litellm toolbox-core
# PyTorch with CUDA for the optional 1D CNN (GTX 1650 → CUDA 12.x build)
pip install torch --index-url https://download.pytorch.org/whl/cu124
```

## 4. Smoke test

```bash
docker compose --profile core ps                      # postgres + minio healthy
psql postgresql://ecg:ecg@localhost:5432/ecg -c '\dn'  # schemas raw, staging, marts, ml, stream
python -c "import duckdb, wfdb, neurokit2, sklearn; print('ok')"
curl http://localhost:11434/api/tags                  # Ollama answers from the Windows host
```

## 5. Layout

```
ecg-platform-oss/
├── docker-compose.yml      # all services, by profile
├── .env.example            # copy to .env
├── wslconfig.example       # memory limits for WSL2 on a 16 GB laptop
├── sql/init/01_schemas.sql # warehouse schemas, read-only agent role, core tables
├── dags/                   # Airflow DAGs (week 6+)
├── dbt/                    # dbt project: staging → marts (week 5+)
├── streaming/              # ECG device simulator + Kafka consumer (week 7)
├── ml/                     # training scripts, MLflow runs (week 10–11, 14)
└── agent/                  # ADK agent + MCP Toolbox tools.yaml (week 12–13)
```
