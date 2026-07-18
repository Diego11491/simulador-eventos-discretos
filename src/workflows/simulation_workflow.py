"""Flujo completo de simulación."""

from __future__ import annotations

from dataclasses import dataclass, replace

import pandas as pd

from src.simulation.config import SimulationConfig
from src.simulation.experiments import run_replications, compare_server_configurations
from src.analytics.statistics import summarize_replications, recommend_configuration
from src.analytics.charts import generate_all_charts
from src.exporters.exporter import export_powerbi_dataset
from src.ml.demand_prediction import build_synthetic_demand_history, predict_next_arrivals_per_hour
from src.optimization.genetic_optimizer import run_genetic_optimization, get_best_genetic_solution


@dataclass
class SimulationWorkflowResult:
    detail_df: pd.DataFrame
    queue_df: pd.DataFrame
    summary_df: pd.DataFrame
    comparison_df: pd.DataFrame
    stage_df: pd.DataFrame
    demand_prediction_df: pd.DataFrame
    genetic_optimization_df: pd.DataFrame
    executive_summary_df: pd.DataFrame
    recommendation: str
    paths: dict[str, str]


def execute_full_simulation_workflow(
    config: SimulationConfig,
    output_dir: str = "outputs",
    min_servers: int = 1,
    max_servers: int = 6,
) -> SimulationWorkflowResult:
    """Ejecuta el proceso completo de punta a punta."""

    config.validate()

    demand_prediction_df = pd.DataFrame()
    effective_config = config

    # 1. Predicción de demanda opcional.
    # Si se activa, reemplaza las llegadas por hora por una predicción simple.
    if config.use_ml_prediction:
        history_df = build_synthetic_demand_history(seed=config.seed)
        predicted_arrivals, demand_prediction_df = predict_next_arrivals_per_hour(history_df)
        effective_config = replace(config, arrivals_per_hour=predicted_arrivals)

    # 2. Ejecutar réplicas de simulación para la configuración seleccionada.
    detail_df, queue_df, summary_df, stage_df = run_replications(effective_config)

    # 3. Comparar servidores por búsqueda simple.
    comparison_df = compare_server_configurations(
        base_config=effective_config,
        min_servers=min_servers,
        max_servers=max_servers,
    )

    # 4. Algoritmo genético opcional.
    genetic_optimization_df = pd.DataFrame()
    genetic_solution = {}

    if config.use_genetic_optimization:
        genetic_optimization_df = run_genetic_optimization(
            base_config=effective_config,
            min_servers=min_servers,
            max_servers=max_servers,
        )
        genetic_solution = get_best_genetic_solution(genetic_optimization_df)

    # 5. Resumen ejecutivo.
    executive_summary_df = summarize_replications(summary_df)

    # 6. Recomendación automática.
    recommendation = recommend_configuration(
        comparison_df=comparison_df,
        genetic_solution=genetic_solution,
    )

    # 7. Exportación para Power BI.
    export_paths = export_powerbi_dataset(
        detail_df=detail_df,
        queue_df=queue_df,
        summary_df=summary_df,
        comparison_df=comparison_df,
        stage_df=stage_df,
        demand_prediction_df=demand_prediction_df,
        genetic_optimization_df=genetic_optimization_df,
        output_dir=output_dir,
    )

    # 8. Gráficos PNG.
    chart_paths = generate_all_charts(
        summary_df=summary_df,
        comparison_df=comparison_df,
        optimization_df=genetic_optimization_df,
        output_dir=output_dir,
    )

    paths = {**export_paths, **chart_paths}

    return SimulationWorkflowResult(
        detail_df=detail_df,
        queue_df=queue_df,
        summary_df=summary_df,
        comparison_df=comparison_df,
        stage_df=stage_df,
        demand_prediction_df=demand_prediction_df,
        genetic_optimization_df=genetic_optimization_df,
        executive_summary_df=executive_summary_df,
        recommendation=recommendation,
        paths=paths,
    )
