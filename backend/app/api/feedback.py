from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.models.database import get_db
from app.dependencies.auth import require_active_user
from app.models.models import Estimation, ModelFeedback
from pydantic import BaseModel

router = APIRouter(dependencies=[Depends(require_active_user)])


class FeedbackCreate(BaseModel):
    estimation_id: int | None = None
    agent_context: str
    accepted: bool
    notes: str | None = None


class FeedbackResponse(BaseModel):
    id: int
    estimation_id: int | None
    agent_context: str
    accepted: bool
    notes: str | None
    created_at: str

    class Config:
        from_attributes = True


@router.post("/", response_model=FeedbackResponse)
async def submit_feedback(payload: FeedbackCreate, db: Session = Depends(get_db)):
    if payload.estimation_id:
        estimation = db.query(Estimation).filter(Estimation.id == payload.estimation_id).first()
        if not estimation:
            raise HTTPException(status_code=404, detail="Estimativa não encontrada")

    feedback = ModelFeedback(
        estimation_id=payload.estimation_id,
        agent_context=payload.agent_context,
        accepted=payload.accepted,
        notes=payload.notes,
    )
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    return FeedbackResponse.from_orm(feedback)


@router.get("/", response_model=List[FeedbackResponse])
async def list_feedback(db: Session = Depends(get_db)):
    feedbacks = db.query(ModelFeedback).order_by(ModelFeedback.created_at.desc()).limit(200).all()
    return [FeedbackResponse.from_orm(fb) for fb in feedbacks]
