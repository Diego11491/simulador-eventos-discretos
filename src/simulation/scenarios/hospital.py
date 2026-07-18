"""Escenario Hospital.

Flujo:
    recepción -> triage -> consultorio -> laboratorio -> farmacia -> salida
"""

from src.simulation.scenarios.generic_flow import GenericFlowScenario


class HospitalScenario(GenericFlowScenario):
    """Simula atención de pacientes en un hospital."""

    scenario_name = "hospital"
    entity_label = "paciente"

    stages = [
        {"name": "recepcion", "capacity": 1, "mean_multiplier": 0.40},
        {"name": "triage", "capacity": 1, "mean_multiplier": 0.60},
        {"name": "consultorio", "capacity": "servers", "mean_multiplier": 1.60},
        {"name": "laboratorio", "capacity": 1, "mean_multiplier": 1.20},
        {"name": "farmacia", "capacity": 1, "mean_multiplier": 0.50},
    ]
