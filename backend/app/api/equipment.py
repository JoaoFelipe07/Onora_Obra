from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.models.database import get_db
from app.dependencies.auth import require_active_user
from app.models.models import Equipment, EquipmentAllocation
from pydantic import BaseModel

router = APIRouter(dependencies=[Depends(require_active_user)])

class EquipmentCreate(BaseModel):
    name: str
    type: str
    model: Optional[str] = None
    hourly_cost: float
    capacity: Optional[str] = None

class EquipmentResponse(BaseModel):
    id: int
    name: str
    type: str
    model: Optional[str] = None
    status: str
    hourly_cost: float
    capacity: Optional[str] = None
    last_maintenance: Optional[datetime] = None
    next_maintenance: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class EquipmentAllocationCreate(BaseModel):
    project_id: int
    equipment_id: int
    start_date: datetime
    end_date: Optional[datetime] = None

@router.post("/", response_model=EquipmentResponse)
async def create_equipment(equipment: EquipmentCreate, db: Session = Depends(get_db)):
    """Cadastrar novo equipamento"""
    db_equipment = Equipment(**equipment.dict())
    db.add(db_equipment)
    db.commit()
    db.refresh(db_equipment)
    return db_equipment

@router.get("/", response_model=List[EquipmentResponse])
async def get_equipment(status: str = None, db: Session = Depends(get_db)):
    """Listar equipamentos com filtro opcional por status"""
    query = db.query(Equipment)
    if status:
        query = query.filter(Equipment.status == status)
    return query.all()

@router.get("/{equipment_id}", response_model=EquipmentResponse)
async def get_equipment_by_id(equipment_id: int, db: Session = Depends(get_db)):
    """Obter equipamento específico"""
    equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if not equipment:
        raise HTTPException(status_code=404, detail="Equipamento não encontrado")
    return equipment

@router.post("/allocate")
async def allocate_equipment(allocation: EquipmentAllocationCreate, db: Session = Depends(get_db)):
    """Alocar equipamento para um projeto"""
    
    # Verificar se equipamento está disponível
    equipment = db.query(Equipment).filter(Equipment.id == allocation.equipment_id).first()
    if not equipment:
        raise HTTPException(status_code=404, detail="Equipamento não encontrado")
    
    if equipment.status != "disponivel":
        raise HTTPException(status_code=400, detail="Equipamento não está disponível")
    
    # Criar alocação
    db_allocation = EquipmentAllocation(**allocation.dict())
    db.add(db_allocation)
    
    # Atualizar status do equipamento
    equipment.status = "em_uso"
    
    db.commit()
    db.refresh(db_allocation)
    
    return {
        "message": "Equipamento alocado com sucesso",
        "allocation_id": db_allocation.id,
        "equipment": equipment.name,
        "project_id": allocation.project_id
    }

@router.put("/{equipment_id}/status")
async def update_equipment_status(equipment_id: int, status: str, db: Session = Depends(get_db)):
    """Atualizar status do equipamento"""
    
    valid_statuses = ["disponivel", "em_uso", "manutencao"]
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Status deve ser um de: {valid_statuses}")
    
    equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
    if not equipment:
        raise HTTPException(status_code=404, detail="Equipamento não encontrado")
    
    equipment.status = status
    db.commit()
    
    return {"message": f"Status do equipamento atualizado para: {status}"}

@router.get("/analytics/utilization")
async def get_equipment_utilization(db: Session = Depends(get_db)):
    """Análise de utilização de equipamentos"""
    
    from sqlalchemy import func
    
    # Equipamentos por status
    status_counts = db.query(
        Equipment.status,
        func.count(Equipment.id)
    ).group_by(Equipment.status).all()
    
    # Top equipamentos mais utilizados
    most_used = db.query(
        Equipment.name,
        Equipment.type,
        func.sum(EquipmentAllocation.hours_used)
    ).join(EquipmentAllocation).group_by(
        Equipment.id, Equipment.name, Equipment.type
    ).order_by(
        func.sum(EquipmentAllocation.hours_used).desc()
    ).limit(10).all()
    
    return {
        "status_distribution": [
            {"status": status, "count": count} for status, count in status_counts
        ],
        "most_utilized": [
            {
                "equipment": name,
                "type": eq_type,
                "total_hours": hours or 0
            } for name, eq_type, hours in most_used
        ]
    }