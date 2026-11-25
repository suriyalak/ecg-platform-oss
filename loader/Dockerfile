FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir wfdb neurokit2 pandas numpy "psycopg[binary]" boto3
COPY features.py load_features.py ./
ENTRYPOINT ["python", "load_features.py"]
