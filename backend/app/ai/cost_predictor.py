import numpy as np
import pandas as pd
from typing import Dict, List
import joblib
import os
from pathlib import Path

class CostPredictor:
    """Modelo de IA para predição de custos de materiais em construção rodoviária"""
    
    def __init__(self):
        self.model = None
        self.material_costs_db = self._load_material_database()
        self.regional_factors = self._load_regional_factors()
        self.model_path = Path("backend/artifacts/cost_predictor.joblib")
        if self.model_path.exists():
            try:
                self.model = joblib.load(self.model_path)
            except Exception:
                self.model = None
        
    def _load_material_database(self) -> Dict:
        """Base de dados de custos históricos de materiais"""
        return {
            "asfalto": {"base_cost": 450.0, "unit": "m³", "variance": 0.15},
            "concreto": {"base_cost": 280.0, "unit": "m³", "variance": 0.12},
            "brita": {"base_cost": 45.0, "unit": "m³", "variance": 0.20},
            "areia": {"base_cost": 35.0, "unit": "m³", "variance": 0.18},
            "cimento": {"base_cost": 32.0, "unit": "saca", "variance": 0.10},
            "aco": {"base_cost": 5.8, "unit": "kg", "variance": 0.25},
            "tubulacao": {"base_cost": 85.0, "unit": "m", "variance": 0.15},
            "sinalizacao": {"base_cost": 1200.0, "unit": "unidade", "variance": 0.30},
            "meio_fio": {"base_cost": 22.0, "unit": "m", "variance": 0.12},
            "pavimentacao": {"base_cost": 85.0, "unit": "m²", "variance": 0.18}
        }
    
    def _load_regional_factors(self) -> Dict:
        """Fatores regionais que afetam custos"""
        return {
            "sudeste": 1.1,
            "sul": 1.05,
            "nordeste": 0.9,
            "norte": 1.15,
            "centro-oeste": 0.95,
            "default": 1.0
        }
    
    def predict_cost(self, material_type: str, quantity: float, 
                    project_type: str = None, location: str = None) -> Dict:
        """Predizer custo de material usando IA"""
        
        model_prediction = self._predict_with_model(material_type, quantity, project_type, location)

        if model_prediction is not None:
            unit_cost = model_prediction
            confidence = 0.9
        elif material_type.lower() not in self.material_costs_db:
            # Estimar custo baseado em materiais similares
            base_cost = 100.0  # Valor padrão
            confidence = 0.3
        else:
            material_data = self.material_costs_db[material_type.lower()]
            base_cost = material_data["base_cost"]
            variance = material_data["variance"]
            confidence = 0.85
        
        # Aplicar fatores regionais
        regional_factor = self._get_regional_factor(location)
        
        # Aplicar fatores de projeto
        project_factor = self._get_project_factor(project_type)
        
        # Simular variação de mercado
        market_variation = np.random.normal(1.0, 0.05)  # Variação de ±5%
        
        # Calcular preço final
        unit_cost = base_cost * regional_factor * project_factor * market_variation
        
        # Aplicar desconto por quantidade (economia de escala)
        if quantity > 1000:
            quantity_discount = 0.95
            confidence += 0.05
        elif quantity > 100:
            quantity_discount = 0.98
        else:
            quantity_discount = 1.0
        
        final_unit_cost = unit_cost * quantity_discount
        
        return {
            "unit_cost": round(final_unit_cost, 2),
            "confidence": min(confidence, 0.95),
            "factors_applied": {
                "regional": regional_factor,
                "project_type": project_factor,
                "quantity_discount": quantity_discount,
                "market_variation": round(market_variation, 3)
            }
        }

    def _predict_with_model(self, material_type: str, quantity: float, project_type: str | None, location: str | None) -> float | None:
        if self.model is None:
            return None
        sample = pd.DataFrame(
            [
                {
                    "material_type": material_type,
                    "quantity": quantity,
                    "road_type": project_type or "",
                    "location": location or "",
                    "total_length": 0.0,
                    "budget": 0.0,
                }
            ]
        )
        try:
            prediction = float(self.model.predict(sample)[0])
            return max(prediction, 0.0)
        except Exception:
            return None
    
    def _get_regional_factor(self, location: str) -> float:
        """Obter fator regional baseado na localização"""
        if not location:
            return 1.0
        
        location_lower = location.lower()
        for region, factor in self.regional_factors.items():
            if region in location_lower:
                return factor
        
        return self.regional_factors["default"]
    
    def _get_project_factor(self, project_type: str) -> float:
        """Fator baseado no tipo de projeto"""
        if not project_type:
            return 1.0
        
        factors = {
            "urbana": 1.2,  # Mais caro devido complexidade urbana
            "rural": 0.9,   # Mais barato mas com logística
            "rodovia": 1.1  # Padrão para rodovias
        }
        
        return factors.get(project_type.lower(), 1.0)
    
    def generate_full_estimation(self, road_type: str, total_length: float, 
                               location: str = None) -> List[Dict]:
        """Gerar estimativa completa para um projeto rodoviário"""
        
        estimations = []
        
        if not total_length:
            total_length = 10.0  # km padrão
        
        # Definir materiais necessários baseado no tipo da estrada
        materials_needed = self._get_materials_by_road_type(road_type, total_length)
        
        for material_spec in materials_needed:
            prediction = self.predict_cost(
                material_type=material_spec["material_type"],
                quantity=material_spec["quantity"],
                project_type=road_type,
                location=location
            )
            
            estimation = {
                "material_type": material_spec["material_type"],
                "quantity": material_spec["quantity"],
                "unit": material_spec["unit"],
                "unit_cost": prediction["unit_cost"],
                "total_cost": prediction["unit_cost"] * material_spec["quantity"],
                "confidence": prediction["confidence"]
            }
            
            estimations.append(estimation)
        
        return estimations
    
    def _get_materials_by_road_type(self, road_type: str, length_km: float) -> List[Dict]:
        """Definir materiais necessários baseado no tipo de estrada"""
        
        # Largura média da estrada (metros)
        width_mapping = {
            "urbana": 12,
            "rural": 8,
            "rodovia": 14
        }
        
        width = width_mapping.get(road_type.lower(), 10)
        area_m2 = length_km * 1000 * width  # Área total em m²
        
        materials = [
            {
                "material_type": "pavimentacao",
                "quantity": area_m2,
                "unit": "m²"
            },
            {
                "material_type": "asfalto",
                "quantity": area_m2 * 0.05,  # 5cm de espessura
                "unit": "m³"
            },
            {
                "material_type": "brita",
                "quantity": area_m2 * 0.20,  # Base de brita
                "unit": "m³"
            },
            {
                "material_type": "areia",
                "quantity": area_m2 * 0.10,  # Sub-base de areia
                "unit": "m³"
            }
        ]
        
        # Materiais específicos por tipo
        if road_type.lower() == "urbana":
            materials.extend([
                {
                    "material_type": "meio_fio",
                    "quantity": length_km * 1000 * 2,  # Ambos os lados
                    "unit": "m"
                },
                {
                    "material_type": "sinalizacao",
                    "quantity": length_km * 10,  # Placas e sinalização
                    "unit": "unidade"
                }
            ])
        
        elif road_type.lower() == "rodovia":
            materials.extend([
                {
                    "material_type": "sinalizacao",
                    "quantity": length_km * 15,  # Mais sinalização
                    "unit": "unidade"
                },
                {
                    "material_type": "tubulacao",
                    "quantity": length_km * 100,  # Drenagem
                    "unit": "m"
                }
            ])
        
        return materials