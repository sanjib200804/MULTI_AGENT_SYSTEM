# Agentra Deployment Guide (`docs/DEPLOY.md`)

## 1. Quick Start (Docker Compose)

Set required secrets in your root `.env` (Compose will fail fast if `POSTGRES_PASSWORD` or `JWT_SECRET_KEY` are missing):

```bash
POSTGRES_PASSWORD=change-me-strong-password
JWT_SECRET_KEY=change-me-32-byte-secret
SANDBOX_MANAGER_TOKEN=change-me-internal-token
OPENAI_API_KEY=sk-...
```

Boot the full stack:

```bash
docker compose up --build -d
```

## 2. Database Migrations (Alembic)

For a fresh database:

```bash
cd backend/services/chat && alembic upgrade head
```

For an already-populated database:

```bash
cd backend/services/chat && alembic stamp head
```

## 3. Health Checks

| Service | URL |
| :--- | :--- |
| API Gateway | `http://localhost:8000/health` |
| Auth Service | `http://localhost:8001/health` |
| Chat Service | `http://localhost:8002/health` |
| Agent Service | `http://localhost:8003/health` |
| Sandbox Manager | `http://localhost:8004/health` |

## 4. Security Notes

- Only `sandbox-manager` mounts `/var/run/docker.sock`; `agent-service` communicates over `SANDBOX_MANAGER_URL` with `X-Sandbox-Token`.
- Never commit `.env` files or expose `sandbox-manager` (`8004`) publicly.
