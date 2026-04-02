FROM python:3.11-slim

WORKDIR /app/user-service

COPY user-service/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY common-lib /app/common-lib
COPY user-service /app/user-service

EXPOSE 8002

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8002"]
