FROM python:3.11-slim

WORKDIR /app/chat-service

COPY chat-service/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY common-lib /app/common-lib
COPY chat-service /app/chat-service

EXPOSE 8003

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8003"]
