"""Escenario Banco.

Flujo:
    llegada -> cola -> caja -> salida
"""

from src.simulation.scenarios.generic_flow import GenericFlowScenario


class BankScenario(GenericFlowScenario):
    """Simula atención de clientes en cajas bancarias."""

    scenario_name = "banco"
    entity_label = "cliente"

    stages = [
        {"name": "caja", "capacity": "servers", "mean_multiplier": 1.0},
    ]
