import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel, Field

from app.models.database import get_db
from app.models.models import Project, Estimation, Equipment, ProgressReport
from app.monitoring.metrics import REGISTRY, record_from_request
from app.dependencies.auth import require_active_user

router = APIRouter(dependencies=[Depends(require_active_user)])

logger = logging.getLogger("onora.analytics")

INSIGHTS_AUDIT: Dict[str, Any] = {
    "total_calls": 0,
    "ultima_chamada": None,
}


class InsightRequest(BaseModel):
    cronograma: Dict[str, Any] = Field(default_factory=dict)
    materiais: Dict[str, Any] = Field(default_factory=dict)
    seguranca: Dict[str, Any] = Field(default_factory=dict)


def _value_from_keys(data: Dict[str, Any], keys: List[str], default: Any = None) -> Any:
    for key in keys:
        if key in data and data[key] is not None:
            return data[key]
    return default


@router.post("/insights")
async def generate_remote_insights(payload: InsightRequest, request: Request):
    """Consolida análises locais em um conjunto de insights acionáveis."""

    inicio = datetime.utcnow()
    cronograma = payload.cronograma or {}
    materiais = payload.materiais or {}
    seguranca = payload.seguranca or {}

    risco_atraso = _as_float(
        _value_from_keys(cronograma, ["riscoAtrasoPercent", "risco_atraso_percent", "risco_atraso"]),
        default=0.0,
    )
    progresso_medio = _as_float(
        _value_from_keys(cronograma, ["progressoMedio", "progresso_medio"]),
        default=0.0,
    )
    variacao_materiais = _as_float(
        _value_from_keys(materiais, ["variacaoPercent", "variacao_percent"]),
        default=0.0,
    )
    risco_acidente = _as_float(
        _value_from_keys(seguranca, ["riscoAcidente", "risco_acidente"]),
        default=0.0,
    )

    tarefas_prioritarias = sorted(
        _ensure_list(
            _value_from_keys(
                cronograma,
                ["tarefasSensibilizadas", "tarefas_sensibilizadas", "tarefasPrioritarias"],
                [],
            )
        ),
        key=lambda tarefa: _as_float(tarefa.get("prioridade"), 0.0),
        reverse=True,
    )[:3]

    reposicoes = _ensure_list(_value_from_keys(materiais, ["reposicao", "reposicoes"], []))
    alertas_cronograma = _ensure_list(_value_from_keys(cronograma, ["alertas"], []))
    alertas_materiais = _ensure_list(_value_from_keys(materiais, ["alertas"], []))
    alertas_seguranca = _ensure_list(_value_from_keys(seguranca, ["alertas"], []))

    metas_em_48h: List[Dict[str, Any]] = []
    prazo_48h = (datetime.utcnow() + timedelta(hours=48)).strftime("%Y-%m-%dT%H:%M:%SZ")

    for tarefa in tarefas_prioritarias:
        prioridade = _as_float(tarefa.get("prioridade"), 0.0)
        if prioridade < 60:
            continue
        metas_em_48h.append({
            "tipo": "cronograma",
            "descricao": f"Recuperar progresso da tarefa {tarefa.get('nome', tarefa.get('id', 'sem-identificacao'))}",
            "deadline": prazo_48h,
            "referencia": tarefa.get("id"),
            "prioridade": round(prioridade, 1),
        })

    for item in reposicoes:
        quantidade = _as_float(item.get("quantidadeSugerida"), 0.0)
        prioridade_item = str(item.get("prioridade", "")).lower()
        if quantidade <= 0 and prioridade_item != "alta":
            continue
        metas_em_48h.append({
            "tipo": "materiais",
            "descricao": f"Confirmar recompra do item {item.get('item', item.get('nome', 'material'))}",
            "deadline": prazo_48h,
            "referencia": item.get("item") or item.get("nome"),
            "prioridade": 75 if prioridade_item == "alta" else 60,
        })

    alertas_dedicados = list(dict.fromkeys(alertas_cronograma + alertas_materiais + alertas_seguranca))

    recomendacoes = []
    recomendacoes.extend(_ensure_list(_value_from_keys(cronograma, ["sugestoes"], [])))
    if risco_atraso >= 70:
        recomendacoes.append("Ativar plano de recuperação de cronograma para tarefas críticas nos próximos 5 dias.")
    if abs(variacao_materiais) >= 12:
        recomendacoes.append("Revisar consumo de materiais e ajustar planejamento de compras.")
    if risco_acidente >= 60:
        recomendacoes.append("Executar inspeção de segurança nas frentes com maior risco nas próximas 24h.")

    recomendacoes = list(dict.fromkeys(recomendacoes))

    desvios_materiais = max(0.0, abs(variacao_materiais) - 5.0)
    indice_saude = round(
        max(0.0, min(100.0, 100.0 - risco_atraso * 0.45 - desvios_materiais * 1.5 - risco_acidente * 0.25)),
        1,
    )

    painel = {
        "riscoAtrasoPercent": round(risco_atraso, 1),
        "progressoMedioPercent": round(progresso_medio, 1),
        "variacaoMateriaisPercent": round(variacao_materiais, 2),
        "riscoSegurancaPercent": round(risco_acidente, 1),
        "indiceSaude": indice_saude,
        "tarefasCriticas": len(_ensure_list(_value_from_keys(cronograma, ["tarefasCriticas", "tarefas_criticas"], []))),
        "reposicoesPendentes": len(reposicoes),
        "alertasAtivos": len(alertas_dedicados),
    }

    prioridades_formatadas = [
        {
            "id": tarefa.get("id"),
            "nome": tarefa.get("nome", tarefa.get("id", "sem-identificacao")),
            "prioridade": round(_as_float(tarefa.get("prioridade"), 0.0), 1),
            "atrasoDias": _as_float(tarefa.get("atrasoDias"), 0.0),
            "progressoPercent": _as_float(tarefa.get("progresso"), 0.0),
            "acaoSugerida": tarefa.get("acaoRecomendada") or tarefa.get("acao") or tarefa.get("sugestao"),
        }
        for tarefa in tarefas_prioritarias
    ]

    agora = datetime.utcnow()
    INSIGHTS_AUDIT["total_calls"] += 1
    INSIGHTS_AUDIT["ultima_chamada"] = agora
    logger.info(
        "Insights consolidados",
        extra={
            "risco_atraso": risco_atraso,
            "variacao_materiais": variacao_materiais,
            "risco_acidente": risco_acidente,
            "tarefas_prioritarias": len(prioridades_formatadas),
        },
    )

    auditoria = {
        "totalChamadas": INSIGHTS_AUDIT["total_calls"],
        "ultimaChamadaUTC": agora.strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

    resposta = {
        "origem": "onora-backend",
        "gerado_em": agora.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mensagem": "Insights consolidados a partir das análises locais recebidas.",
        "painel": painel,
        "prioridades": prioridades_formatadas,
        "metas48h": metas_em_48h,
        "alertas": alertas_dedicados,
        "recomendacoes": recomendacoes,
        "auditoria": auditoria,
    }

    duracao = (datetime.utcnow() - inicio).total_seconds() * 1000
    record_from_request(request, 200, duracao)
    return resposta


def _ensure_list(value: Any) -> List[Any]:
    if isinstance(value, list):
        return value
    return []


def _as_float(value: Any, default: float = 0.0) -> float:
    try:
        if value is None:
            return default
        return float(value)
    except (TypeError, ValueError):
        return default


@router.get("/dashboard")
async def get_dashboard_data(db: Session = Depends(get_db)):
    """Obter dados para o dashboard principal"""
    
    # Estatísticas gerais
    total_projects = db.query(Project).count()
    active_projects = db.query(Project).filter(Project.status == "execucao").count()
    completed_projects = db.query(Project).filter(Project.status == "finalizado").count()
    
    # Valor total dos projetos
    total_budget = db.query(func.sum(Project.budget)).scalar() or 0
    
    # Equipamentos disponíveis
    available_equipment = db.query(Equipment).filter(Equipment.status == "disponivel").count()
    equipment_in_use = db.query(Equipment).filter(Equipment.status == "em_uso").count()
    
    # Projetos por tipo de estrada
    projects_by_type = db.query(
        Project.road_type, 
        func.count(Project.id)
    ).group_by(Project.road_type).all()
    
    # Custos por material (top 5)
    material_costs = db.query(
        Estimation.material_type,
        func.sum(Estimation.total_cost)
    ).group_by(Estimation.material_type).order_by(
        func.sum(Estimation.total_cost).desc()
    ).limit(5).all()
    
    return {
        "summary": {
            "total_projects": total_projects,
            "active_projects": active_projects,
            "completed_projects": completed_projects,
            "total_budget": total_budget,
            "available_equipment": available_equipment,
            "equipment_in_use": equipment_in_use
        },
        "projects_by_type": [
            {"type": ptype, "count": count} for ptype, count in projects_by_type
        ],
        "top_material_costs": [
            {"material": material, "total_cost": cost} for material, cost in material_costs
        ]
    }

@router.get("/project/{project_id}/progress")
async def get_project_progress(project_id: int, db: Session = Depends(get_db)):
    """Obter progresso detalhado de um projeto"""
    
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        return {"error": "Projeto não encontrado"}
    
    # Relatórios de progresso
    progress_reports = db.query(ProgressReport).filter(
        ProgressReport.project_id == project_id
    ).order_by(ProgressReport.report_date.desc()).limit(10).all()
    
    # Último percentual de conclusão
    latest_progress = progress_reports[0].completion_percentage if progress_reports else 0
    
    # Custos realizados vs estimados
    total_estimated = db.query(func.sum(Estimation.total_cost)).filter(
        Estimation.project_id == project_id
    ).scalar() or 0
    
    return {
        "project_info": {
            "name": project.name,
            "status": project.status,
            "budget": project.budget,
            "completion_percentage": latest_progress
        },
        "progress_timeline": [
            {
                "date": report.report_date.isoformat(),
                "completion": report.completion_percentage,
                "description": report.work_done_description,
                "workforce": report.workforce_count
            } for report in progress_reports
        ],
        "cost_analysis": {
            "estimated_total": total_estimated,
            "budget": project.budget,
            "variance": (project.budget - total_estimated) if project.budget else 0
        }
    }

@router.get("/efficiency-metrics")
async def get_efficiency_metrics(db: Session = Depends(get_db)):
    """Métricas de eficiência geral do sistema"""
    
    # Projetos com atraso (estimativa simples)
    delayed_projects = db.query(Project).filter(
        Project.status == "execucao",
        Project.end_date < func.now()
    ).count()
    
    # Taxa de precisão da IA (projetos com estimativas de IA)
    ai_estimations_count = db.query(Estimation).filter(
        Estimation.ai_predicted == True
    ).count()
    
    # Média de confiança das predições de IA
    avg_confidence = db.query(func.avg(Estimation.confidence_score)).filter(
        Estimation.ai_predicted == True
    ).scalar() or 0
    
    return {
        "delayed_projects": delayed_projects,
        "ai_estimations_generated": ai_estimations_count,
        "ai_confidence_average": round(avg_confidence, 2),
        "system_utilization": {
            "projects_using_ai": ai_estimations_count > 0,
            "equipment_tracking_active": True,
            "progress_monitoring_active": True
        }
    }


@router.get("/metrics")
async def get_monitoring_metrics():
    """Retorna resumo das métricas de requisições registradas."""
    return REGISTRY.summary()