FROM python:3.11-slim

WORKDIR /app/api-gateway

COPY api-gateway/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY common-lib /app/common-lib
COPY api-gateway /app/api-gateway

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
