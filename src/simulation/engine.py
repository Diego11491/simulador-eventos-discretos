"""Motor principal de simulación.

Este archivo se encarga de crear el entorno de SimPy y ejecutar un escenario.
"""

from __future__ import annotations

import simpy
import numpy as np
import pandas as pd

from src.simulation.config import SimulationConfig
from src.simulation.scenarios.bank import BankScenario
from src.simulation.scenarios.hospital import HospitalScenario
from src.simulation.scenarios.factory import FactoryScenario
from src.simulation.scenarios.call_center import CallCenterScenario
from src.simulation.scenarios.supermarket import SupermarketScenario
from src.simulation.scenarios.printing import PrintingScenario


SCENARIO_CLASSES = {
    "banco": BankScenario,
    "hospital": HospitalScenario,
    "fabrica": FactoryScenario,
    "call_center": CallCenterScenario,
    "supermercado": SupermarketScenario,
    "impresiones": PrintingScenario,
}


def run_single_simulation(
    config: SimulationConfig,
    replication: int = 1,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Ejecuta una sola corrida de simulación discreta."""

    config.validate()

    # Ambiente de SimPy: controla el reloj de simulación.
    env = simpy.Environment()

    # Semilla controlada para reproducibilidad.
    rng = np.random.default_rng(config.seed + replication)

    scenario_class = SCENARIO_CLASSES[config.scenario]
    scenario = scenario_class(env=env, config=config, rng=rng, replication=replication)

    detail_df, queue_df, metadata = scenario.run()
    stage_df = metadata.get("stage_records", pd.DataFrame())

    summary_df = _build_summary(config, replication, detail_df, queue_df, metadata)

    return detail_df, queue_df, summary_df, stage_df


def _build_summary(
    config: SimulationConfig,
    replication: int,
    detail_df: pd.DataFrame,
    queue_df: pd.DataFrame,
    metadata: dict,
) -> pd.DataFrame:
    """Calcula los indicadores principales de una corrida."""

    served = len(detail_df)
    generated = int(metadata.get("generated_entities", served))
    not_finished = max(0, generated - served)

    if served == 0:
        wait_mean = wait_max = wait_min = system_mean = service_mean = 0.0
    else:
        wait_mean = float(detail_df["wait_minutes"].mean())
        wait_max = float(detail_df["wait_minutes"].max())
        wait_min = float(detail_df["wait_minutes"].min())
        system_mean = float(detail_df["system_minutes"].mean())
        service_mean = float(detail_df["service_minutes"].mean())

    if queue_df.empty:
        avg_queue = max_queue = 0.0
    else:
        avg_queue = float(queue_df["queue_length"].mean())
        max_queue = float(queue_df["queue_length"].max())

    # Utilización del recurso:
    # tiempo total ocupado / capacidad total disponible.
    capacity_minutes = max(1.0, float(metadata.get("resource_capacity_minutes", 1.0)))
    total_service_time = float(metadata.get("total_service_time", 0.0))
    utilization = min(1.0, total_service_time / capacity_minutes)

    productivity_per_hour = served / (config.duration_minutes / 60)

    return pd.DataFrame(
        [
            {
                "replication": replication,
                "scenario": config.scenario,
                "servers": config.servers,
                "arrivals_per_hour": config.arrivals_per_hour,
                "service_mean_minutes": config.service_mean_minutes,
                "duration_minutes": config.duration_minutes,
                "generated_entities": generated,
                "served_entities": served,
                "not_finished_entities": not_finished,
                "avg_wait_minutes": round(wait_mean, 4),
                "max_wait_minutes": round(wait_max, 4),
                "min_wait_minutes": round(wait_min, 4),
                "avg_system_minutes": round(system_mean, 4),
                "avg_service_minutes": round(service_mean, 4),
                "avg_queue_length": round(avg_queue, 4),
                "max_queue_length": round(max_queue, 4),
                "utilization_pct": round(utilization * 100, 2),
                "idle_pct": round((1 - utilization) * 100, 2),
                "productivity_per_hour": round(productivity_per_hour, 4),
            }
        ]
    )
