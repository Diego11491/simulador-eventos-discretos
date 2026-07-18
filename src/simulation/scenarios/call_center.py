"""Escenario Call Center.

Flujo:
    llamada -> IVR -> operador -> supervisor -> fin
"""

from src.simulation.scenarios.generic_flow import GenericFlowScenario


class CallCenterScenario(GenericFlowScenario):
    """Simula llamadas atendidas por operadores."""

    scenario_name = "call_center"
    entity_label = "llamada"

    stages = [
        {"name": "ivr", "capacity": 9999, "mean_multiplier": 0.20},
        {"name": "operador", "capacity": "servers", "mean_multiplier": 1.00},
        {"name": "supervisor", "capacity": 1, "mean_multiplier": 0.30},
    ]
