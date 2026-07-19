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
    """Genera una recomendación operativa."""

    if comparison_df.empty:
        return "No hay datos suficientes para recomendar una configuración."

    wait_col = "avg_wait_minutes_mean"
    util_col = "utilization_pct_mean"

    df = comparison_df.copy().sort_values("servers")

    # Buscamos una configuración razonable:
    # espera baja y utilización operativa aceptable.
    target_wait = 10.0

    balanced = df[
        (df[wait_col] <= target_wait)
        & (df[util_col] >= 40)
        & (df[util_col] <= 90)
    ]
    
    if not balanced.empty:
        best = balanced.iloc[0]
        
        recommendation = (
            f"Se recomienda operar con {int(best['servers'])} recursos disponibles, "
            f"porque cumple el objetivo de espera y mantiene una utilización operativa razonable. "
            f"La espera promedio estimada sería {best[wait_col]:.2f} minutos "
            f"y la utilización operativa sería {best[util_col]:.2f}%."
        )
    else:
        best = df.sort_values(wait_col).iloc[0]

        if best[wait_col] > target_wait or best[util_col] >= 95:
            recommendation = (
                f"La mejor alternativa dentro del rango evaluado fue operar con "
                f"{int(best['servers'])} recursos disponibles; sin embargo, el sistema aún muestra "
                f"señales de saturación. La espera promedio estimada sería {best[wait_col]:.2f} minutos "
                f"y la utilización operativa sería {best[util_col]:.2f}%. "
                f"Se recomienda ampliar el rango de recursos evaluados o revisar el tiempo promedio "
                f"de atención del proceso."
            )
        else:
            recommendation = (
                f"Se recomienda operar con {int(best['servers'])} recursos disponibles, "
                f"porque presenta la menor espera promedio entre las alternativas evaluadas. "
                f"La espera promedio estimada sería {best[wait_col]:.2f} minutos "
                f"y la utilización operativa sería {best[util_col]:.2f}%."
            )

    if genetic_solution:
        recommendation += (
            f" Como referencia adicional, el algoritmo genético encontró "
            f"{int(genetic_solution.get('servers', 0))} recursos como mejor alternativa "
            f"según su función de costo."
        )
        

    return recommendation
