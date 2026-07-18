"""Predicción simple de demanda.

Este módulo implementa una regresión lineal básica usando NumPy.
No busca ser un modelo avanzado, sino demostrar cómo Machine Learning puede
alimentar la simulación con una demanda estimada.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def build_synthetic_demand_history(seed: int = 42, days: int = 30) -> pd.DataFrame:
    """Genera datos históricos ficticios de demanda."""

    rng = np.random.default_rng(seed)
    day = np.arange(1, days + 1)
    is_weekend = ((day % 7) >= 6).astype(int)
    promotion = rng.integers(0, 2, size=days)

    demand = 25 + 0.25 * day + 8 * is_weekend + 5 * promotion + rng.normal(0, 3, size=days)

    return pd.DataFrame(
        {
            "day": day,
            "is_weekend": is_weekend,
            "promotion": promotion,
            "historical_arrivals_per_hour": np.maximum(1, demand).round(2),
        }
    )


def predict_next_arrivals_per_hour(history_df: pd.DataFrame) -> tuple[float, pd.DataFrame]:
    """Predice la demanda del siguiente día mediante regresión lineal."""

    x = history_df[["day", "is_weekend", "promotion"]].to_numpy(dtype=float)
    y = history_df["historical_arrivals_per_hour"].to_numpy(dtype=float)

    # Agregamos columna de unos para el intercepto.
    x_design = np.column_stack([np.ones(len(x)), x])

    # Estimación de coeficientes por mínimos cuadrados.
    coefficients, *_ = np.linalg.lstsq(x_design, y, rcond=None)

    next_day = int(history_df["day"].max() + 1)
    next_is_weekend = 1 if (next_day % 7) >= 6 else 0
    next_promotion = 0

    next_x = np.array([1, next_day, next_is_weekend, next_promotion], dtype=float)
    prediction = float(next_x @ coefficients)

    result_df = history_df.copy()
    result_df["type"] = "historico"

    predicted_row = pd.DataFrame(
        [
            {
                "day": next_day,
                "is_weekend": next_is_weekend,
                "promotion": next_promotion,
                "historical_arrivals_per_hour": round(prediction, 2),
                "type": "prediccion",
            }
        ]
    )

    result_df = pd.concat([result_df, predicted_row], ignore_index=True)

    return max(1.0, round(prediction, 2)), result_df
