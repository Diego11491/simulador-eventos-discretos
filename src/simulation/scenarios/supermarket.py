"""Escenario Supermercado.

Flujo:
    ingreso -> carrito -> caja -> empaque -> salida
"""

from src.simulation.scenarios.generic_flow import GenericFlowScenario


class SupermarketScenario(GenericFlowScenario):
    """Simula clientes en un supermercado."""

    scenario_name = "supermercado"
    entity_label = "cliente"

    stages = [
        {"name": "carrito", "capacity": 9999, "mean_multiplier": 0.20},
        {"name": "caja", "capacity": "servers", "mean_multiplier": 1.00},
        {"name": "empaque", "capacity": 1, "mean_multiplier": 0.40},
    ]
