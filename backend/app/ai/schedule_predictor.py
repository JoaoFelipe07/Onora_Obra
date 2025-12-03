import numpy as np
from typing import Dict, List, Tuple
from datetime import datetime, timedelta
import random

class SchedulePredictor:
    """Modelo de IA para predição de cronogramas em construção rodoviária"""
    
    def __init__(self):
        self.productivity_rates = self._load_productivity_database()
        self.weather_impact = self._load_weather_factors()
        self.equipment_efficiency = self._load_equipment_data()
    
    def _load_productivity_database(self) -> Dict:
        """Taxas de produtividade por tipo de atividade"""
        return {
            "terraplanagem": {"rate_per_day": 500, "unit": "m³", "weather_sensitive": True},
            "pavimentacao": {"rate_per_day": 800, "unit": "m²", "weather_sensitive": True},
            "asfalto": {"rate_per_day": 1200, "unit": "m²", "weather_sensitive": True},
            "sinalizacao": {"rate_per_day": 50, "unit": "unidade", "weather_sensitive": False},
            "drenagem": {"rate_per_day": 100, "unit": "m", "weather_sensitive": True},
            "meio_fio": {"rate_per_day": 200, "unit": "m", "weather_sensitive": False}
        }
    
    def _load_weather_factors(self) -> Dict:
        """Fatores de impacto climático na produtividade"""
        return {
            "chuva_leve": 0.8,
            "chuva_forte": 0.3,
            "sol": 1.0,
            "nublado": 0.95,
            "vento_forte": 0.85
        }
    
    def _load_equipment_data(self) -> Dict:
        """Eficiência de equipamentos por tipo"""
        return {
            "escavadeira": {"efficiency": 0.9, "maintenance_factor": 0.95},
            "motoniveladora": {"efficiency": 0.85, "maintenance_factor": 0.90},
            "rolo_compactador": {"efficiency": 0.88, "maintenance_factor": 0.92},
            "caminhao": {"efficiency": 0.92, "maintenance_factor": 0.88}
        }
    
    def predict_project_duration(self, project_data: Dict) -> Dict:
        """Predizer duração total do projeto"""
        
        activities = self._generate_activities_from_project(project_data)
        
        total_duration = 0
        activity_schedule = []
        
        for activity in activities:
            duration = self._calculate_activity_duration(
                activity, 
                project_data.get("location", ""), 
                project_data.get("season", "")
            )
            
            activity_schedule.append({
                "activity": activity["name"],
                "duration_days": duration["duration_days"],
                "start_day": total_duration + 1,
                "end_day": total_duration + duration["duration_days"],
                "confidence": duration["confidence"],
                "risk_factors": duration["risk_factors"]
            })
            
            total_duration += duration["duration_days"]
        
        # Adicionar buffer para imprevistos
        buffer_days = max(int(total_duration * 0.15), 10)  # 15% de buffer
        
        return {
            "estimated_duration_days": total_duration,
            "with_buffer_days": total_duration + buffer_days,
            "estimated_completion_date": self._add_business_days(
                datetime.now(), total_duration + buffer_days
            ).isoformat(),
            "activities_schedule": activity_schedule,
            "overall_confidence": self._calculate_overall_confidence(activity_schedule)
        }
    
    def _generate_activities_from_project(self, project_data: Dict) -> List[Dict]:
        """Gerar atividades baseadas nos dados do projeto"""
        
        road_type = project_data.get("road_type", "rural")
        length_km = project_data.get("total_length", 10.0)
        width_m = {"urbana": 12, "rural": 8, "rodovia": 14}.get(road_type, 10)
        
        area_m2 = length_km * 1000 * width_m
        volume_terra = area_m2 * 0.3  # Volume de terraplanagem
        
        activities = [
            {
                "name": "terraplanagem",
                "quantity": volume_terra,
                "unit": "m³",
                "dependencies": []
            },
            {
                "name": "drenagem",
                "quantity": length_km * 100,
                "unit": "m",
                "dependencies": ["terraplanagem"]
            },
            {
                "name": "pavimentacao",
                "quantity": area_m2,
                "unit": "m²",
                "dependencies": ["terraplanagem", "drenagem"]
            },
            {
                "name": "asfalto",
                "quantity": area_m2,
                "unit": "m²",
                "dependencies": ["pavimentacao"]
            },
            {
                "name": "sinalizacao",
                "quantity": length_km * (15 if road_type == "rodovia" else 10),
                "unit": "unidade",
                "dependencies": ["asfalto"]
            }
        ]
        
        if road_type == "urbana":
            activities.append({
                "name": "meio_fio",
                "quantity": length_km * 1000 * 2,
                "unit": "m",
                "dependencies": ["pavimentacao"]
            })
        
        return activities
    
    def _calculate_activity_duration(self, activity: Dict, location: str, season: str) -> Dict:
        """Calcular duração de uma atividade específica"""
        
        base_rate = self.productivity_rates.get(activity["name"], {
            "rate_per_day": 100,
            "weather_sensitive": True
        })
        
        # Duração base
        base_duration = activity["quantity"] / base_rate["rate_per_day"]
        
        # Fatores de ajuste
        weather_factor = self._get_weather_factor(season, base_rate["weather_sensitive"])
        location_factor = self._get_location_factor(location)
        equipment_factor = self._get_equipment_factor()
        
        # Duração ajustada
        adjusted_duration = base_duration / (weather_factor * location_factor * equipment_factor)
        
        # Arredondar para cima
        duration_days = max(1, int(np.ceil(adjusted_duration)))
        
        # Calcular confiança
        confidence = self._calculate_confidence(activity, weather_factor, location_factor)
        
        # Identificar fatores de risco
        risk_factors = self._identify_risk_factors(activity, season, location)
        
        return {
            "duration_days": duration_days,
            "confidence": confidence,
            "risk_factors": risk_factors,
            "factors": {
                "weather": weather_factor,
                "location": location_factor,
                "equipment": equipment_factor
            }
        }
    
    def _get_weather_factor(self, season: str, weather_sensitive: bool) -> float:
        """Fator de impacto climático"""
        if not weather_sensitive:
            return 1.0
        
        seasonal_factors = {
            "verao": 0.9,      # Calor pode reduzir produtividade
            "inverno": 0.8,    # Chuvas mais frequentes
            "outono": 0.95,    # Período favorável
            "primavera": 0.9   # Possíveis chuvas
        }
        
        return seasonal_factors.get(season.lower(), 0.85)
    
    def _get_location_factor(self, location: str) -> float:
        """Fator baseado na localização"""
        if not location:
            return 1.0
        
        location_lower = location.lower()
        
        # Regiões metropolitanas - mais complexo
        if any(city in location_lower for city in ["aurora", "meridian", "helios"]):
            return 0.8
        
        # Interior - mais fácil acesso
        return 1.0
    
    def _get_equipment_factor(self) -> float:
        """Fator médio de eficiência de equipamentos"""
        efficiencies = [data["efficiency"] for data in self.equipment_efficiency.values()]
        return np.mean(efficiencies)
    
    def _calculate_confidence(self, activity: Dict, weather_factor: float, location_factor: float) -> float:
        """Calcular nível de confiança da predição"""
        
        base_confidence = 0.8
        
        # Reduzir confiança para atividades complexas
        if activity["quantity"] > 10000:
            base_confidence -= 0.1
        
        # Reduzir confiança para condições adversas
        if weather_factor < 0.9:
            base_confidence -= 0.1
        
        if location_factor < 0.9:
            base_confidence -= 0.1
        
        return max(0.5, base_confidence)
    
    def _identify_risk_factors(self, activity: Dict, season: str, location: str) -> List[str]:
        """Identificar fatores de risco"""
        risks = []
        
        if season.lower() == "inverno":
            risks.append("Risco de chuvas frequentes")
        
        if activity["name"] in ["terraplanagem", "pavimentacao"] and season.lower() == "inverno":
            risks.append("Atividade sensível ao clima")
        
        if activity["quantity"] > 5000:
            risks.append("Grande volume de trabalho")
        
        if location and any(city in location.lower() for city in ["aurora", "meridian"]):
            risks.append("Complexidade urbana")
        
        return risks
    
    def _add_business_days(self, start_date: datetime, days: int) -> datetime:
        """Adicionar dias úteis a uma data"""
        current_date = start_date
        days_added = 0
        
        while days_added < days:
            current_date += timedelta(days=1)
            # Considerar apenas dias úteis (segunda a sexta)
            if current_date.weekday() < 5:
                days_added += 1
        
        return current_date
    
    def _calculate_overall_confidence(self, activities: List[Dict]) -> float:
        """Calcular confiança geral do cronograma"""
        if not activities:
            return 0.5
        
        confidences = [act["confidence"] for act in activities]
        return np.mean(confidences)
    
    def analyze_schedule_risks(self, project_data: Dict) -> Dict:
        """Analisar riscos do cronograma"""
        
        schedule = self.predict_project_duration(project_data)
        
        critical_activities = [
            act for act in schedule["activities_schedule"]
            if act["confidence"] < 0.7 or len(act["risk_factors"]) > 2
        ]
        
        return {
            "overall_risk_level": "alto" if len(critical_activities) > 2 else "medio" if len(critical_activities) > 0 else "baixo",
            "critical_activities": critical_activities,
            "recommendations": self._generate_recommendations(critical_activities),
            "contingency_days": max(10, int(schedule["estimated_duration_days"] * 0.2))
        }
    
    def _generate_recommendations(self, critical_activities: List[Dict]) -> List[str]:
        """Gerar recomendações baseadas nos riscos"""
        recommendations = []
        
        if critical_activities:
            recommendations.append("Monitorar de perto as atividades críticas identificadas")
            recommendations.append("Considerar equipes adicionais para atividades de alto risco")
            
        if any("clima" in str(act.get("risk_factors", [])).lower() for act in critical_activities):
            recommendations.append("Planejar atividades alternativas para dias chuvosos")
        
        recommendations.append("Manter equipamentos reserva disponíveis")
        recommendations.append("Estabelecer comunicação frequente com fornecedores")
        
        return recommendations