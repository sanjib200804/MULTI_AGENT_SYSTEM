import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')))

from fastapi import FastAPI
from app.routes.chat_router import router as chat_router
from app.routes.project_router import router as project_router
from app.routes.collab_ws import router as collab_router

# Schema migrations are managed via Alembic:
#   cd backend/services/chat && alembic upgrade head
# For existing populated databases, stamp first:
#   cd backend/services/chat && alembic stamp head

app = FastAPI(title='chat service..')

app.include_router(chat_router)
app.include_router(project_router)
app.include_router(collab_router)

@app.get("/health")
async def health_check():

    return {
        "status": "healthy",
        "service": "chat-service"
    }