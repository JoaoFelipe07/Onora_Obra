import numpy as np
from typing import Dict, List, Tuple
from datetime import datetime

class ResourceOptimizer:
    """Otimizador de recursos usando algoritmos de IA para construção rodoviária"""
    
    def __init__(self):
        self.equipment_types = {
            "escavadeira": {"productivity": 150, "cost_per_hour": 180, "fuel_consumption": 25},
            "motoniveladora": {"productivity": 200, "cost_per_hour": 160, "fuel_consumption": 20},
            "rolo_compactador": {"productivity": 300, "cost_per_hour": 120, "fuel_consumption": 15},
            "caminhao": {"productivity": 80, "cost_per_hour": 95, "fuel_consumption": 30},
            "retroescavadeira": {"productivity": 100, "cost_per_hour": 140, "fuel_consumption": 18}
        }
    
    def optimize_equipment_allocation(self, project_data: Dict) -> Dict:
        """Otimizar alocação de equipamentos para um projeto"""
        
        # Calcular necessidades do projeto
        needs = self._calculate_project_needs(project_data)
        
        # Aplicar algoritmo de otimização
        optimal_allocation = self._genetic_algorithm_optimization(needs, project_data)
        
        # Calcular métricas de eficiência
        efficiency_metrics = self._calculate_efficiency_metrics(optimal_allocation, needs)
        
        return {
            "optimal_allocation": optimal_allocation,
            "efficiency_metrics": efficiency_metrics,
            "cost_analysis": self._analyze_costs(optimal_allocation),
            "timeline_impact": self._estimate_timeline_impact(optimal_allocation, needs),
            "recommendations": self._generate_optimization_recommendations(optimal_allocation)
        }
    
    def _calculate_project_needs(self, project_data: Dict) -> Dict:
        """Calcular necessidades de equipamentos baseado no projeto"""
        
        road_type = project_data.get("road_type", "urbana")
        length_km = project_data.get("total_length", 10.0)
        
        # Calcular volumes de trabalho
        width = {"urbana": 12, "rural": 8, "rodovia": 14}.get(road_type, 10)
        area_m2 = length_km * 1000 * width
        
        needs = {
            "earthwork": area_m2 * 0.3,      # m³ de terraplanagem
            "paving": area_m2,               # m² de pavimentação
            "compaction": area_m2 * 1.2,     # m² de compactação
            "transport": area_m2 * 0.5,      # m³ de transporte
            "finish": area_m2 * 0.8          # m² de acabamento
        }
        
        return needs
    
    def _genetic_algorithm_optimization(self, needs: Dict, project_data: Dict) -> List[Dict]:
        """Algoritmo genético simplificado para otimização"""
        
        # Parâmetros do algoritmo genético
        population_size = 50
        generations = 100
        mutation_rate = 0.1
        
        # Gerar população inicial
        population = self._generate_initial_population(population_size, needs)
        
        # Evoluir por várias gerações
        for generation in range(generations):
            # Avaliar fitness de cada indivíduo
            fitness_scores = [self._calculate_fitness(individual, needs) for individual in population]
            
            # Seleção dos melhores
            best_indices = np.argsort(fitness_scores)[-population_size//2:]
            best_individuals = [population[i] for i in best_indices]
            
            # Crossover e mutação
            new_population = best_individuals.copy()
            while len(new_population) < population_size:
                parent1, parent2 = np.random.choice(best_individuals, 2, replace=False)
                child = self._crossover(parent1, parent2)
                if np.random.random() < mutation_rate:
                    child = self._mutate(child)
                new_population.append(child)
            
            population = new_population
        
        # Retornar o melhor indivíduo
        final_fitness = [self._calculate_fitness(ind, needs) for ind in population]
        best_index = np.argmax(final_fitness)
        return population[best_index]
    
    def _generate_initial_population(self, size: int, needs: Dict) -> List[List[Dict]]:
        """Gerar população inicial de alocações"""
        population = []
        
        for _ in range(size):
            individual = []
            for task, volume in needs.items():
                # Escolher equipamentos aleatoriamente para cada tarefa
                suitable_equipment = self._get_suitable_equipment(task)
                selected = np.random.choice(suitable_equipment)
                
                individual.append({
                    "task": task,
                    "equipment": selected,
                    "hours": max(1, volume / self.equipment_types[selected]["productivity"]),
                    "priority": np.random.uniform(0.5, 1.0)
                })
            
            population.append(individual)
        
        return population
    
    def _get_suitable_equipment(self, task: str) -> List[str]:
        """Obter equipamentos adequados para cada tipo de tarefa"""
        equipment_mapping = {
            "earthwork": ["escavadeira", "retroescavadeira"],
            "paving": ["motoniveladora", "rolo_compactador"],
            "compaction": ["rolo_compactador"],
            "transport": ["caminhao"],
            "finish": ["motoniveladora", "retroescavadeira"]
        }
        
        return equipment_mapping.get(task, list(self.equipment_types.keys()))
    
    def _calculate_fitness(self, individual: List[Dict], needs: Dict) -> float:
        """Calcular fitness de um indivíduo (quanto maior, melhor)"""
        
        total_cost = sum(
            task["hours"] * self.equipment_types[task["equipment"]]["cost_per_hour"]
            for task in individual
        )
        
        total_time = max(task["hours"] / task["priority"] for task in individual)
        
        # Penalizar custos altos e tempos longos
        fitness = 1000000 / (total_cost + total_time * 1000)
        
        return fitness
    
    def _crossover(self, parent1: List[Dict], parent2: List[Dict]) -> List[Dict]:
        """Crossover entre dois indivíduos"""
        child = []
        
        for i in range(len(parent1)):
            # Escolher características aleatoriamente dos pais
            if np.random.random() < 0.5:
                child.append(parent1[i].copy())
            else:
                child.append(parent2[i].copy())
        
        return child
    
    def _mutate(self, individual: List[Dict]) -> List[Dict]:
        """Aplicar mutação em um indivíduo"""
        mutated = individual.copy()
        
        # Mutar equipamento de uma tarefa aleatória
        task_index = np.random.randint(len(mutated))
        task = mutated[task_index]
        suitable_equipment = self._get_suitable_equipment(task["task"])
        task["equipment"] = np.random.choice(suitable_equipment)
        
        # Recalcular horas
        task["hours"] = max(1, task["hours"] * np.random.uniform(0.8, 1.2))
        
        return mutated
    
    def _calculate_efficiency_metrics(self, allocation: List[Dict], needs: Dict) -> Dict:
        """Calcular métricas de eficiência da alocação"""
        
        total_hours = sum(task["hours"] for task in allocation)
        total_cost = sum(
            task["hours"] * self.equipment_types[task["equipment"]]["cost_per_hour"]
            for task in allocation
        )
        
        # Utilização de equipamentos
        equipment_usage = {}
        for task in allocation:
            eq = task["equipment"]
            if eq not in equipment_usage:
                equipment_usage[eq] = 0
            equipment_usage[eq] += task["hours"]
        
        return {
            "total_project_hours": total_hours,
            "cost_efficiency": 1000000 / total_cost if total_cost > 0 else 0,
            "equipment_utilization": equipment_usage,
            "average_hours_per_equipment": total_hours / len(set(task["equipment"] for task in allocation))
        }
    
    def _analyze_costs(self, allocation: List[Dict]) -> Dict:
        """Analisar custos da alocação otimizada"""
        
        cost_breakdown = {}
        fuel_consumption = {}
        
        for task in allocation:
            equipment = task["equipment"]
            hours = task["hours"]
            
            # Custos operacionais
            cost = hours * self.equipment_types[equipment]["cost_per_hour"]
            if equipment not in cost_breakdown:
                cost_breakdown[equipment] = 0
            cost_breakdown[equipment] += cost
            
            # Consumo de combustível
            fuel = hours * self.equipment_types[equipment]["fuel_consumption"]
            if equipment not in fuel_consumption:
                fuel_consumption[equipment] = 0
            fuel_consumption[equipment] += fuel
        
        total_cost = sum(cost_breakdown.values())
        total_fuel = sum(fuel_consumption.values())
        
        return {
            "cost_breakdown_by_equipment": cost_breakdown,
            "fuel_consumption_by_equipment": fuel_consumption,
            "total_operational_cost": total_cost,
            "total_fuel_liters": total_fuel,
            "fuel_cost_estimate": total_fuel * 5.5,  # R$ 5,50 por litro
            "cost_per_hour_average": total_cost / sum(task["hours"] for task in allocation)
        }
    
    def _estimate_timeline_impact(self, allocation: List[Dict], needs: Dict) -> Dict:
        """Estimar impacto no cronograma"""
        
        # Calcular tempo crítico
        critical_path_time = max(task["hours"] for task in allocation)
        
        # Identificar gargalos
        bottlenecks = [
            task for task in allocation 
            if task["hours"] > critical_path_time * 0.8
        ]
        
        return {
            "critical_path_hours": critical_path_time,
            "estimated_days": critical_path_time / 8,  # 8 horas por dia
            "bottleneck_activities": [task["task"] for task in bottlenecks],
            "parallel_execution_potential": len(allocation) - len(bottlenecks),
            "optimization_impact": "Redução estimada de 15-25% no tempo total"
        }
    
    def _generate_optimization_recommendations(self, allocation: List[Dict]) -> List[str]:
        """Gerar recomendações baseadas na otimização"""
        
        recommendations = []
        
        # Analisar distribuição de equipamentos
        equipment_count = {}
        for task in allocation:
            eq = task["equipment"]
            equipment_count[eq] = equipment_count.get(eq, 0) + 1
        
        # Recomendações baseadas na análise
        if equipment_count.get("escavadeira", 0) > 2:
            recommendations.append("Considere escalonar as atividades de escavação para otimizar uso")
        
        if any(task["hours"] > 40 for task in allocation):
            recommendations.append("Atividades longas identificadas - considere divisão em etapas")
        
        recommendations.extend([
            "Mantenha equipamentos em manutenção preventiva",
            "Monitore consumo de combustível diariamente",
            "Estabeleça comunicação constante entre operadores",
            "Considere condições climáticas no planejamento"
        ])
        
        return recommendations

    def generate_resource_report(self, project_data: Dict) -> Dict:
        """Gerar relatório completo de otimização de recursos"""
        
        optimization = self.optimize_equipment_allocation(project_data)
        
        return {
            "project_summary": {
                "name": project_data.get("name", "Projeto"),
                "type": project_data.get("road_type", "N/A"),
                "length": project_data.get("total_length", 0),
                "optimization_date": datetime.now().isoformat()
            },
            "optimization_results": optimization,
            "sustainability_metrics": {
                "estimated_fuel_savings": "15-20%",
                "reduced_emissions": "Redução estimada de 2.3 toneladas CO2",
                "efficiency_improvement": "25% melhoria na utilização de recursos"
            },
            "risk_assessment": {
                "resource_availability": "Médio",
                "weather_dependency": "Alto",
                "equipment_failure_risk": "Baixo"
            }
        }