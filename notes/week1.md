# Week 1 Setup Notes

## Environment
- **OS:** Windows 11 + WSL2 (`Ubuntu-24.04`, allocated 9 GB RAM / 6 CPU cores via `.wslconfig`)
- **Python:** Python 3.12 (`.venv` managed with `uv`)
- **Container Runtime:** Docker Desktop (WSL2 backend)
- **Version Control:** Git + GitHub CLI (`gh`)

## Git & Repository
- **Repository:** `ecg-platform-oss` (Personal Repository)
- **Branch:** `week1/setup`
- **Security Checks:** Confirmed `.env` and `data/` are excluded via `.gitignore`

## Verification Screenshots
### 1. `docker compose ps` (Core Profile Healthy)
![docker compose ps](images/docker_ps.png)

### 2. PostgreSQL Schemas (`\dn`)
![psql schemas](images/psql_dn.png)

## PTB-XL Dataset Summary (`notes/week1_counts.json`)
- **Total Records:** `21,799`
- **Unique Patients:** `18,869`
- **Signal Files (`records100`):** `43,598` files verified locally in `data/ptbxl/`
- **Top 5 SCP Codes:** `SR` (16,748), `NORM` (9,514), `ABQRS` (3,327), `IMI` (2,676), `ASMI` (2,357)

## Learning Log
### อะไรยากที่สุดในสัปดาห์นี้
สิ่งที่ท้าทายที่สุดในสัปดาห์แรกคือการตั้งค่าสภาพแวดล้อมให้ทำงานร่วมกันได้อย่างราบรื่นระหว่าง Windows 11, WSL2 และ Docker Desktop โดยเฉพาะการควบคุมขอบเขตทรัพยากร RAM ผ่าน `.wslconfig` และการจัดการระบบไฟล์ให้อยู่ฝั่ง Linux (`/home`) เพื่อเลี่ยงปัญหาความเร็ว I/O และ line endings (CRLF vs LF) รวมถึงการดาวน์โหลดไฟล์ข้อมูลสัญญาณ PTB-XL (`records100`) จำนวน 43,598 ไฟล์จากเซิร์ฟเวอร์ภายนอก ซึ่งใช้เวลานานมากหากโหลดทีละไฟล์ จนต้องปรับมาใช้การดาวน์โหลดแบบขนาน (`aria2c`) และเขียนสคริปต์ตรวจสอบความครบถ้วนของไฟล์ทุกชิ้น

### อะไรที่อยากรู้ต่อ
ในสัปดาห์ถัดไป อยากเรียนรู้วิธีการนำข้อมูล metadata ของ PTB-XL โหลดเข้าสู่ฐานข้อมูล PostgreSQL ใน schema `raw` อย่างเป็นระบบ การใช้ DuckDB คิวรีไฟล์ข้อมูลขนาดใหญ่โดยตรงเทียบกับ PostgreSQL รวมถึงการออกแบบ data pipeline ในเดือนถัดไปด้วย dbt, Apache Airflow และ Kafka เพื่อส่งต่อข้อมูลเข้าสู่โมเดล ML และ AI Agent อย่างมีมาตรฐาน
