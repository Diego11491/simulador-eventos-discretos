"""Réplicas de simulación y comparación de configuraciones."""

from __future__ import annotations

from dataclasses import replace
import pandas as pd

from src.simulation.config import SimulationConfig
from src.simulation.engine import run_single_simulation
from src.analytics.statistics import summarize_replications


def run_replications(
    config: SimulationConfig,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Ejecuta varias réplicas de simulación."""

    detail_frames: list[pd.DataFrame] = []
    queue_frames: list[pd.DataFrame] = []
    summary_frames: list[pd.DataFrame] = []
    stage_frames: list[pd.DataFrame] = []

    for replication in range(1, config.replications + 1):
        detail_df, queue_df, summary_df, stage_df = run_single_simulation(
            config=config,
            replication=replication,
        )

        detail_frames.append(detail_df)
        queue_frames.append(queue_df)
        summary_frames.append(summary_df)
        stage_frames.append(stage_df)

    detail_all = pd.concat(detail_frames, ignore_index=True) if detail_frames else pd.DataFrame()
    queue_all = pd.concat(queue_frames, ignore_index=True) if queue_frames else pd.DataFrame()
    summary_all = pd.concat(summary_frames, ignore_index=True) if summary_frames else pd.DataFrame()
    stage_all = pd.concat(stage_frames, ignore_index=True) if stage_frames else pd.DataFrame()

    return detail_all, queue_all, summary_all, stage_all


def compare_server_configurations(
    base_config: SimulationConfig,
    min_servers: int = 1,
    max_servers: int = 6,
) -> pd.DataFrame:
    """Compara escenarios variando el número de servidores."""

    frames: list[pd.DataFrame] = []

    for servers in range(min_servers, max_servers + 1):
        config = replace(base_config, servers=servers)
        _, _, summary_df, _ = run_replications(config)

        aggregated = summarize_replications(summary_df)
        aggregated["servers"] = servers
        aggregated["scenario"] = config.scenario
        aggregated["arrivals_per_hour"] = config.arrivals_per_hour
        aggregated["service_mean_minutes"] = config.service_mean_minutes
        aggregated["duration_minutes"] = config.duration_minutes
        aggregated["replications"] = config.replications
        frames.append(aggregated)

    return pd.concat(frames, ignore_index=True)
