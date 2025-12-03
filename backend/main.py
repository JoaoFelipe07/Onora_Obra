from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app.api import projects, estimations, analytics, equipment, feedback, auth
from app.models.database import engine, get_db, Base
from app.models.models import Project, Estimation, Equipment, EquipmentAllocation, ProgressReport
from app.core.config import settings
from app.services.startup import ensure_initial_admin
import uvicorn

# Criar tabelas
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Onora Obras - AI para Construção Civil Rodoviária",
    description="API para gestão inteligente de projetos de construção rodoviária",
    version="1.0.0"
)

# Configurar CORS para permitir acesso do frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir rotas
app.include_router(projects.router, prefix="/api/projects", tags=["Projetos"])
app.include_router(estimations.router, prefix="/api/estimations", tags=["Estimativas"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])
app.include_router(feedback.router, prefix="/api/feedback", tags=["Feedback"])
app.include_router(equipment.router, prefix="/api/equipment", tags=["Equipamentos"])
app.include_router(auth.router, prefix="/api/auth", tags=["Autenticação"])


@app.on_event("startup")
def on_startup() -> None:
    ensure_initial_admin()

@app.get("/")
async def root():
    return {
        "message": "Onora Obras - API de IA para Construção Civil Rodoviária",
        "version": "1.0.0",
        "status": "ativo"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "onora-obras-api"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)