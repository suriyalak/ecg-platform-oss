#!/usr/bin/env bash
# ตรวจทุกชั้นของเครื่อง — พิมพ์ OK/FAIL ต่อข้อ ไม่หยุดที่ข้อแรกที่พัง
set -u; cd "$(dirname "$0")/.."; set -a; source .env 2>/dev/null; set +a
ok(){ printf '  OK   %s\n' "$1"; }; fail(){ printf '  FAIL %s  -> %s\n' "$1" "$2"; FAILS=$((FAILS+1)); }; FAILS=0
check(){ local name=$1 hint=$2; shift 2; if "$@" >/dev/null 2>&1; then ok "$name"; else fail "$name" "$hint"; fi; }

echo "== เครื่องมือใน WSL"
check "uv"            "หัวข้อ 6.1"  uv --version
check "python 3.12"   "หัวข้อ 6.2"  bash -c 'python --version | grep -q "3.12"'
check "venv active"   "source .venv/bin/activate" bash -c '[ -n "${VIRTUAL_ENV:-}" ]'
check "ไลบรารีหลัก"  "หัวข้อ 6.3"  python -c 'import pandas,duckdb,psycopg,sklearn,xgboost,mlflow,evidently,confluent_kafka,great_expectations,litellm,google.adk'
check "dbt"           "หัวข้อ 6.3"  dbt --version
check "psql 16"       "หัวข้อ 8.1"  bash -c 'psql --version | grep -q " 16\."'
check "git + gh auth" "หัวข้อ 5.3"  gh auth status
check "docker"        "หัวข้อ 4.2 WSL integration" docker info
check "nvidia-smi"    "หัวข้อ 2 ไดรเวอร์ NVIDIA" nvidia-smi

echo "== บริการ Docker (เฉพาะที่เปิดอยู่)"
running(){ docker compose ps --status running --services 2>/dev/null | grep -qx "$1"; }
running postgres && check "postgres"  "docker compose logs postgres" psql -c 'select 1'
running postgres && check "schemas"   "psql -f sql/init/01_schemas.sql" bash -c "psql -tAc \"select count(*) from information_schema.schemata where schema_name in ('raw','staging','marts','ml','stream','ops')\" | grep -qx 6"
running postgres && check "agent_ro read-only" "หัวข้อ 10.1" bash -c "PGPASSWORD=$AGENT_RO_PASSWORD psql -U agent_ro -c 'create table marts.x(i int)' 2>&1 | grep -Eq 'read-only|permission denied'"
running minio    && check "minio"     "docker compose logs minio" curl -sf http://localhost:9000/minio/health/live
running airflow  && check "airflow"   "docker compose logs airflow" curl -sf http://localhost:8080/api/v2/monitor/health
running kafka    && check "kafka"     "หัวข้อ 14" docker compose exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:9092 --list
running mlflow   && check "mlflow"    "docker compose logs mlflow" curl -sf http://localhost:5000/health
running metabase && check "metabase"  "รอ 1-2 นาทีแล้วลองใหม่" curl -sf http://localhost:3000/api/health
running grafana  && check "grafana"   "docker compose logs grafana" curl -sf http://localhost:3001/api/health
running toolbox  && check "toolbox"   "หัวข้อ 12.3" curl -sf http://localhost:5055/mcp -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'

echo "== LLM"
check "ollama จาก WSL"       "หัวข้อ 11.2 OLLAMA_HOST / 11.4" curl -sf "${OLLAMA_API_BASE:-http://localhost:11434}/api/tags"
check "qwen3:4b มีในเครื่อง" "ollama pull qwen3:4b" bash -c "curl -s ${OLLAMA_API_BASE:-http://localhost:11434}/api/tags | grep -q 'qwen3:4b'"
check "ollama จาก container" "หัวข้อ 11.4" docker run --rm curlimages/curl -sf http://host.docker.internal:11434/api/tags

echo; [ "$FAILS" -eq 0 ] && echo "ทุกอย่างพร้อม ✔" || echo "พัง $FAILS ข้อ — ดูหัวข้อที่ระบุและหัวข้อ 14"
