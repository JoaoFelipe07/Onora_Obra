from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from .database import Base
from datetime import datetime


class User(Base):
    __tablename__ = 'users'
    __table_args__ = (UniqueConstraint('email', name='uq_users_email'),)

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    last_login_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    refresh_tokens = relationship('RefreshToken', back_populates='user', cascade='all, delete-orphan')

class Project(Base):
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    description = Column(Text)
    location = Column(String)
    start_date = Column(DateTime, default=datetime.utcnow)
    end_date = Column(DateTime)
    status = Column(String, default="planejamento")  # planejamento, execucao, finalizado
    budget = Column(Float)
    road_type = Column(String)  # urbana, rural, rodovia
    total_length = Column(Float)  # km
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relacionamentos
    estimations = relationship("Estimation", back_populates="project")
    equipment_allocations = relationship("EquipmentAllocation", back_populates="project")
    progress_reports = relationship("ProgressReport", back_populates="project")

class Estimation(Base):
    __tablename__ = "estimations"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    material_type = Column(String)
    quantity = Column(Float)
    unit = Column(String)
    unit_cost = Column(Float)
    total_cost = Column(Float)
    ai_predicted = Column(Boolean, default=False)
    confidence_score = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relacionamento
    project = relationship("Project", back_populates="estimations")
    feedbacks = relationship("ModelFeedback", back_populates="estimation")

class Equipment(Base):
    __tablename__ = "equipment"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    type = Column(String)  # escavadeira, motoniveladora, rolo_compactador, etc
    model = Column(String)
    status = Column(String, default="disponivel")  # disponivel, em_uso, manutencao
    hourly_cost = Column(Float)
    capacity = Column(String)
    last_maintenance = Column(DateTime)
    next_maintenance = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relacionamentos
    allocations = relationship("EquipmentAllocation", back_populates="equipment")

class EquipmentAllocation(Base):
    __tablename__ = "equipment_allocations"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    equipment_id = Column(Integer, ForeignKey("equipment.id"))
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    hours_used = Column(Float)
    efficiency_score = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relacionamentos
    project = relationship("Project", back_populates="equipment_allocations")
    equipment = relationship("Equipment", back_populates="allocations")

class ProgressReport(Base):
    __tablename__ = "progress_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    report_date = Column(DateTime, default=datetime.utcnow)
    completion_percentage = Column(Float)
    work_done_description = Column(Text)
    delays = Column(Text)
    weather_conditions = Column(String)
    workforce_count = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relacionamento
    project = relationship("Project", back_populates="progress_reports")


class ModelFeedback(Base):
    __tablename__ = "model_feedbacks"

    id = Column(Integer, primary_key=True, index=True)
    estimation_id = Column(Integer, ForeignKey("estimations.id"), nullable=True)
    agent_context = Column(String, nullable=False)
    accepted = Column(Boolean, default=True)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    estimation = relationship("Estimation", back_populates="feedbacks")


class RefreshToken(Base):
    __tablename__ = 'refresh_tokens'

    id = Column(Integer, primary_key=True, index=True)
    token_hash = Column(String(128), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    user_agent = Column(String(256))
    ip_address = Column(String(64))
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)
    revoked = Column(Boolean, default=False)
    replaced_by_token = Column(String(128))

    user = relationship('User', back_populates='refresh_tokens')