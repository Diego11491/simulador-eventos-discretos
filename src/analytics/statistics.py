"""Cálculo de indicadores para análisis operativo."""

from __future__ import annotations

import pandas as pd


def summarize_replications(summary_df: pd.DataFrame) -> pd.DataFrame:
    """Resume las réplicas en métricas promedio, mínimo, máximo y desviación."""

    if summary_df.empty:
        return pd.DataFrame()

    metrics = {
        "served_entities": ["mean", "min", "max", "std"],
        "avg_wait_minutes": ["mean", "min", "max", "std"],
        "avg_system_minutes": ["mean", "min", "max", "std"],
        "avg_queue_length": ["mean", "min", "max", "std"],
        "max_queue_length": ["mean", "min", "max"],
        "utilization_pct": ["mean", "min", "max", "std"],
        "idle_pct": ["mean"],
        "productivity_per_hour": ["mean", "min", "max", "std"],
    }

    aggregated = summary_df.agg(metrics)
    flat = {}

    for metric in aggregated.columns:
        for stat_name, value in aggregated[metric].items():
            if pd.isna(value):
                value = 0
            flat[f"{metric}_{stat_name}"] = round(float(value), 4)

    return pd.DataFrame([flat])


summarize_monte_carlo = summarize_replications


def recommend_configuration(
    comparison_df: pd.DataFrame,
    genetic_solution: dict | None = None,
) -> str:
    """Genera una recomendación operativa para la exposición."""

    if comparison_df.empty:
        return "No hay datos suficientes para recomendar una configuración."

    wait_col = "avg_wait_minutes_mean"
    util_col = "utilization_pct_mean"

    reasonable = comparison_df[
        (comparison_df[util_col] >= 60)
        & (comparison_df[util_col] <= 90)
    ]

    if reasonable.empty:
        best = comparison_df.sort_values(wait_col).iloc[0]
    else:
        best = reasonable.sort_values(wait_col).iloc[0]

    recommendation = (
        f"Por comparación de escenarios, se recomienda usar {int(best['servers'])} servidores. "
        f"La espera promedio estimada sería {best[wait_col]:.2f} minutos, "
        f"con una utilización promedio de {best[util_col]:.2f}%."
    )

    if genetic_solution:
        recommendation += (
            f" El algoritmo genético encontró como mejor alternativa "
            f"{int(genetic_solution.get('servers', 0))} servidores, "
            f"con un costo fitness de {float(genetic_solution.get('fitness_cost', 0)):.2f}."
        )

    return recommendation
