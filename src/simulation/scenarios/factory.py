"""Escenario Fábrica.

Flujo:
    materia prima -> corte -> ensamblaje -> control de calidad -> empaque -> salida
"""

from src.simulation.scenarios.generic_flow import GenericFlowScenario


class FactoryScenario(GenericFlowScenario):
    """Simula una línea de producción simple."""

    scenario_name = "fabrica"
    entity_label = "producto"

    stages = [
        {"name": "materia_prima", "capacity": 1, "mean_multiplier": 0.50},
        {"name": "corte", "capacity": "servers", "mean_multiplier": 1.10},
        {"name": "ensamblaje", "capacity": "servers", "mean_multiplier": 1.50},
        {"name": "control_calidad", "capacity": 1, "mean_multiplier": 0.70},
        {"name": "empaque", "capacity": 1, "mean_multiplier": 0.50},
    ]
