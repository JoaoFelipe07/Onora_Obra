from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from typing import List, Dict
from datetime import datetime
from pydantic import BaseModel

app = FastAPI(
    title="Onora Obras - AI para Construção Civil Rodoviária",
    description="API para gestão inteligente de projetos de construção rodoviária",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Modelos Pydantic
class Project(BaseModel):
    id: int
    name: str
    description: str = ""
    location: str = ""
    status: str = "planejamento"
    budget: float = 0
    road_type: str = "urbana"
    total_length: float = 0
    created_at: str

# Dados mockados em memória
projects_db = [
    {
        "id": 1,
        "name": "Corredor Aurora - Lote Leste",
        "description": "Corredor experimental com camada inteligente e sensores embutidos",
        "location": "Distrito Aurora, TR",
        "status": "execucao",
        "budget": 4100000.00,
        "road_type": "urbana",
        "total_length": 6.2,
        "created_at": "2024-01-15T10:00:00Z"
    },
    {
        "id": 2,
        "name": "Via Boreal - Segmento K7", 
        "description": "Recapeamento resiliente com ligante polímero",
        "location": "Colônia Boreal, AR",
        "status": "planejamento",
        "budget": 2260000.00,
        "road_type": "rural",
        "total_length": 18.5,
        "created_at": "2024-02-01T08:30:00Z"
    },
    {
        "id": 3,
        "name": "Anel Solaris - Expansão Prisma",
        "description": "Ampliação com corredores autônomos e acostamento energético",
        "location": "Cinturão Solaris, ZN",
        "status": "finalizado",
        "budget": 13250000.00,
        "road_type": "rodovia",
        "total_length": 14.8,
        "created_at": "2023-08-10T14:15:00Z"
    }
]

dashboard_data = {
    "summary": {
        "total_projects": 12,
        "active_projects": 5,
        "completed_projects": 7,
        "total_budget": 15000000,
        "available_equipment": 8,
        "equipment_in_use": 4
    },
    "projects_by_type": [
        {"type": "urbana", "count": 5},
        {"type": "rural", "count": 4},
        {"type": "rodovia", "count": 3}
    ],
    "top_material_costs": [
        {"material": "asfalto", "total_cost": 850000},
        {"material": "concreto", "total_cost": 620000},
        {"material": "brita", "total_cost": 450000},
        {"material": "aço", "total_cost": 380000}
    ]
}

# Rotas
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

@app.get("/api/projects/", response_model=List[Dict])
async def get_projects():
    """Listar todos os projetos"""
    return projects_db

@app.get("/api/analytics/dashboard")
async def get_dashboard_data():
    """Obter dados para o dashboard principal"""
    return dashboard_data

@app.get("/api/equipment/")
async def get_equipment():
    """Listar equipamentos"""
    return [
        {
            "id": 1,
            "name": "Escavadeira HX-320 Solstice",
            "type": "escavadeira",
            "model": "HX320-S",
            "status": "disponivel",
            "hourly_cost": 172.00,
            "capacity": "1.1m³"
        },
        {
            "id": 2,
            "name": "Niveladora Boreal G4",
            "type": "motoniveladora", 
            "model": "Boreal G4",
            "status": "em_uso",
            "hourly_cost": 165.00,
            "capacity": "3.5m"
        }
    ]

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)