FROM node:22-slim AS web
WORKDIR /web
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.13-slim
WORKDIR /app
COPY backend/requirements.txt backend/
RUN pip install --no-cache-dir -r backend/requirements.txt
COPY backend/ backend/
COPY samples/ samples/
COPY --from=web /web/dist static/
ENV HOST=0.0.0.0 PORT=10000 STATIC_DIR=/app/static DATA_DIR=/tmp/noticeradar
CMD ["python", "backend/local_server.py"]
