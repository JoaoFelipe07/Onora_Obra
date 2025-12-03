from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.models.database import get_db
from app.dependencies.auth import require_active_user
from app.models.models import Estimation, Project
from app.ai.cost_predictor import CostPredictor
from pydantic import BaseModel

router = APIRouter(dependencies=[Depends(require_active_user)])

# Inicializar o modelo de IA para predição de custos
cost_predictor = CostPredictor()


def _performance_placeholder() -> dict[str, str]:
    return {
        "titulo": "Performance assistida por IA",
        "descricao": (
            "Em breve, indicadores automáticos de consumo de combustível, "
            "produtividade e alertas de manutenção preventiva."
        ),
    }

class EstimationCreate(BaseModel):
    project_id: int
    material_type: str
    quantity: float
    unit: str
    unit_cost: float = None

class EstimationResponse(BaseModel):
    id: int
    project_id: int
    material_type: str
    quantity: float
    unit: str
    unit_cost: float
    total_cost: float
    ai_predicted: bool
    confidence_score: float = None
    performance_ai: dict | None = None
    
    class Config:
        from_attributes = True

@router.post("/", response_model=EstimationResponse)
async def create_estimation(estimation: EstimationCreate, db: Session = Depends(get_db)):
    """Criar nova estimativa de custo/material"""
    
    # Verificar se o projeto existe
    project = db.query(Project).filter(Project.id == estimation.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Projeto não encontrado")
    
    # Se não foi fornecido unit_cost, usar IA para predizer
    if estimation.unit_cost is None:
        prediction = cost_predictor.predict_cost(
            material_type=estimation.material_type,
            quantity=estimation.quantity,
            project_type=project.road_type,
            location=project.location
        )
        unit_cost = prediction["unit_cost"]
        confidence_score = prediction["confidence"]
        ai_predicted = True
    else:
        unit_cost = estimation.unit_cost
        confidence_score = None
        ai_predicted = False
    
    total_cost = unit_cost * estimation.quantity

    performance_ai = _performance_placeholder() if ai_predicted else None
    
    db_estimation = Estimation(
        project_id=estimation.project_id,
        material_type=estimation.material_type,
        quantity=estimation.quantity,
        unit=estimation.unit,
        unit_cost=unit_cost,
        total_cost=total_cost,
        ai_predicted=ai_predicted,
        confidence_score=confidence_score
    )
    
    db.add(db_estimation)
    db.commit()
    db.refresh(db_estimation)
    response = EstimationResponse.from_orm(db_estimation)
    response.performance_ai = performance_ai
    return response

@router.get("/project/{project_id}", response_model=List[EstimationResponse])
async def get_project_estimations(project_id: int, db: Session = Depends(get_db)):
    """Obter todas as estimativas de um projeto"""
    estimations = db.query(Estimation).filter(Estimation.project_id == project_id).all()
    responses = [EstimationResponse.from_orm(est) for est in estimations]
    for response in responses:
        if response.ai_predicted:
            response.performance_ai = response.performance_ai or _performance_placeholder()
    return responses

@router.post("/ai-predict")
async def predict_project_costs(project_id: int, db: Session = Depends(get_db)):
    """Usar IA para gerar estimativas completas para um projeto"""
    
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Projeto não encontrado")
    
    # Gerar estimativas baseadas no tipo de obra e extensão
    predictions = cost_predictor.generate_full_estimation(
        road_type=project.road_type,
        total_length=project.total_length,
        location=project.location
    )
    
    created_estimations: List[Estimation] = []
    for pred in predictions:
        db_estimation = Estimation(
            project_id=project_id,
            material_type=pred["material_type"],
            quantity=pred["quantity"],
            unit=pred["unit"],
            unit_cost=pred["unit_cost"],
            total_cost=pred["total_cost"],
            ai_predicted=True,
            confidence_score=pred["confidence"]
        )
        db.add(db_estimation)
        db.flush()
        created_estimations.append(db_estimation)
    
    db.commit()
    for est in created_estimations:
        db.refresh(est)

    responses = [EstimationResponse.from_orm(est) for est in created_estimations]
    for response in responses:
        response.performance_ai = _performance_placeholder()
    
    return {
        "message": f"Criadas {len(responses)} estimativas com IA",
        "total_estimated_cost": sum(resp.total_cost for resp in responses),
        "estimations": [resp.model_dump() for resp in responses]
    }