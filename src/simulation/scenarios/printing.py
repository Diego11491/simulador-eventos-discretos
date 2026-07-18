"""Escenario Empresa de Impresiones.

Flujo:
    pedido -> diseño -> aprobación -> impresión -> secado -> laminado -> control de calidad -> entrega
"""

from src.simulation.scenarios.generic_flow import GenericFlowScenario


class PrintingScenario(GenericFlowScenario):
    """Simula pedidos en una empresa de impresiones."""

    scenario_name = "impresiones"
    entity_label = "pedido"

    stages = [
        {"name": "diseño", "capacity": "servers", "mean_multiplier": 0.80},
        {"name": "aprobacion", "capacity": 1, "mean_multiplier": 0.40},
        {"name": "impresion", "capacity": "servers", "mean_multiplier": 1.30},
        {"name": "secado", "capacity": 1, "mean_multiplier": 0.80},
        {"name": "laminado", "capacity": 1, "mean_multiplier": 0.70},
        {"name": "control_calidad", "capacity": 1, "mean_multiplier": 0.50},
    ]
