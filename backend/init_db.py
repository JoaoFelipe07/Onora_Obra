#!/usr/bin/env python3
"""
Script para inicializar o banco de dados SQLite com dados de exemplo
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models.database import engine, SessionLocal, Base
from app.models.models import Project, Equipment, Estimation, EquipmentAllocation, ProgressReport
from datetime import datetime, timedelta

def init_database():
    """Inicializar banco de dados com dados de exemplo"""
    
    # Criar todas as tabelas
    Base.metadata.create_all(bind=engine)
    
    # Criar sessão
    db = SessionLocal()
    
    try:
        # Verificar se já existem dados
        if db.query(Project).count() > 0:
            print("Banco de dados já possui dados. Pulando inicialização.")
            return
        
        # Criar projetos de exemplo
        projects = [
            Project(
                name="Corredor Aurora - Lote Leste",
                description="Corredor experimental com sensores de carga distribuídos",
                location="Distrito Aurora, TR",
                status="execucao",
                budget=4100000.00,
                road_type="urbana",
                total_length=6.2
            ),
            Project(
                name="Via Boreal - Segmento K7",
                description="Trecho rural com ligante polímero e drenagem ativa",
                location="Colônia Boreal, AR",
                status="planejamento",
                budget=2260000.00,
                road_type="rural",
                total_length=18.5
            ),
            Project(
                name="Anel Solaris - Expansão Prisma",
                description="Ampliação de pista com corredores autônomos e acostamento energético",
                location="Cinturão Solaris, ZN",
                status="finalizado",
                budget=13250000.00,
                road_type="rodovia",
                total_length=14.8
            )
        ]
        
        for project in projects:
            db.add(project)
        
        # Criar equipamentos de exemplo
        equipment_list = [
            Equipment(
                name="Escavadeira HX-320 Solstice",
                type="escavadeira",
                model="HX320-S",
                status="disponivel",
                hourly_cost=172.00,
                capacity="1.1m³"
            ),
            Equipment(
                name="Niveladora Boreal G4",
                type="motoniveladora",
                model="Boreal G4",
                status="em_uso",
                hourly_cost=165.00,
                capacity="3.5m"
            ),
            Equipment(
                name="Compactador Orion CS5",
                type="rolo_compactador",
                model="Orion CS5",
                status="disponivel",
                hourly_cost=118.00,
                capacity="2.0m"
            ),
            Equipment(
                name="Caminhão Atlas 480",
                type="caminhao",
                model="Atlas 480",
                status="em_uso",
                hourly_cost=98.00,
                capacity="14m³"
            ),
            Equipment(
                name="Retro Nebula 220",
                type="retroescavadeira",
                model="Nebula 220",
                status="manutencao",
                hourly_cost=136.00,
                capacity="0.7m³"
            )
        ]
        
        for equipment in equipment_list:
            db.add(equipment)
        
        # Commit para obter IDs
        db.commit()
        
        # Criar estimativas de exemplo
        estimations = [
            Estimation(
                project_id=1,
                material_type="asfalto_inteligente",
                quantity=2100.00,
                unit="m³",
                unit_cost=468.00,
                total_cost=982800.00,
                ai_predicted=True,
                confidence_score=0.89
            ),
            Estimation(
                project_id=1,
                material_type="brita_luminosa",
                quantity=4300.00,
                unit="m³",
                unit_cost=48.00,
                total_cost=206400.00,
                ai_predicted=True,
                confidence_score=0.92
            ),
            Estimation(
                project_id=1,
                material_type="sinalizacao_quantica",
                quantity=70,
                unit="unidade",
                unit_cost=1340.00,
                total_cost=93800.00,
                ai_predicted=True,
                confidence_score=0.78
            ),
            Estimation(
                project_id=2,
                material_type="asfalto_inteligente",
                quantity=6600.00,
                unit="m³",
                unit_cost=452.00,
                total_cost=2983200.00,
                ai_predicted=True,
                confidence_score=0.85
            )
        ]
        
        for estimation in estimations:
            db.add(estimation)
        
        # Criar relatórios de progresso
        progress_reports = [
            ProgressReport(
                project_id=1,
                report_date=datetime.now() - timedelta(days=6),
                completion_percentage=62.0,
                work_done_description="Malha inteligente instalada e sensores calibrados no trecho L2.",
                delays="Replanejamento logístico de 2 dias",
                weather_conditions="Céu encoberto",
                workforce_count=27
            ),
            ProgressReport(
                project_id=1,
                report_date=datetime.now() - timedelta(days=14),
                completion_percentage=44.0,
                work_done_description="Base drenante concluída e pista piloto liberada.",
                delays=None,
                weather_conditions="Tempo firme",
                workforce_count=29
            )
        ]
        
        for report in progress_reports:
            db.add(report)
        
        # Commit final
        db.commit()
        
        print("Banco de dados inicializado com sucesso!")
        print(f"- {len(projects)} projetos criados")
        print(f"- {len(equipment_list)} equipamentos criados")
        print(f"- {len(estimations)} estimativas criadas")
        print(f"- {len(progress_reports)} relatórios de progresso criados")
        
    except Exception as e:
        print(f"Erro ao inicializar banco de dados: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_database()