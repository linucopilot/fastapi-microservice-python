FROM python:3.11-slim

WORKDIR /app/auth-service

COPY auth-service/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY common-lib /app/common-lib
COPY auth-service /app/auth-service

EXPOSE 8001

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
