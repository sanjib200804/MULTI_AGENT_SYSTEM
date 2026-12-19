FROM python:3.11-slim

WORKDIR /app

COPY backend/services/agent/requirements.txt ./requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

COPY backend/shared ./shared
COPY backend/services/agent/app ./app

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port $PORT --reload"]