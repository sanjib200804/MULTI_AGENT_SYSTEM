import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')))

from fastapi import FastAPI
from sqlalchemy import text
import uvicorn
from app.routes.auth_routes import route
from app.database.database import Base, engine
from app.config.db_config import settings


Base.metadata.create_all(
    bind=engine
)

# Migrate users table from legacy credits columns to 5-hour rolling token quota
try:
    with engine.connect() as conn:
        conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS tokens INTEGER NOT NULL DEFAULT 10000;"))
        conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS token_limit INTEGER NOT NULL DEFAULT 10000;"))
        conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS tokens_reset_at TIMESTAMPTZ NOT NULL DEFAULT (NOW() + INTERVAL '5 hours');"))
        conn.execute(text("ALTER TABLE users DROP COLUMN IF EXISTS credit;"))
        conn.execute(text('ALTER TABLE users DROP COLUMN IF EXISTS "totalCredits";'))
        conn.commit()
        print("Auth DB migration complete: replaced credits with 5-hour token quota.")
except Exception as migration_error:
    print(f"Auth DB migration warning: {migration_error}")


app = FastAPI(
    title="Auth Service",
    description="Authentication microservice for Multi-Agent AI System",
    version="1.0.0"
)


app.include_router(route)


@app.get("/health")
async def health_check():

    return {
        "status": "healthy",
        "service": "auth-service"
    }


@app.get("/")
async def root():

    return {
        "message": "Auth Service is running"
    }