"""Algoritmo genético básico para optimizar servidores."""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pandas as pd

from src.simulation.config import SimulationConfig
from src.simulation.experiments import run_replications


def run_genetic_optimization(
    base_config: SimulationConfig,
    min_servers: int = 1,
    max_servers: int = 10,
    generations: int = 6,
    population_size: int = 8,
    mutation_rate: float = 0.25,
) -> pd.DataFrame:
    """Ejecuta una optimización genética simple.

    Cada individuo representa una cantidad de servidores.
    """

    rng = np.random.default_rng(base_config.seed + 999)
    population = rng.integers(min_servers, max_servers + 1, size=population_size)

    records: list[dict] = []

    for generation in range(1, generations + 1):
        evaluated = []

        for servers in population:
            config = replace(
                base_config,
                servers=int(servers),
                # Para que la optimización sea rápida, se usan menos réplicas.
                replications=max(5, min(base_config.replications, 15)),
            )

            _, _, summary_df, _ = run_replications(config)

            avg_wait = float(summary_df["avg_wait_minutes"].mean())
            utilization = float(summary_df["utilization_pct"].mean())
            productivity = float(summary_df["productivity_per_hour"].mean())

            # Función de costo:
            # menor espera es mejor, pero demasiados servidores también cuesta.
            idle_penalty = max(0, 60 - utilization) * 0.08
            cost = avg_wait + (int(servers) * 0.35) + idle_penalty

            evaluated.append((int(servers), cost, avg_wait, utilization, productivity))

            records.append(
                {
                    "generation": generation,
                    "servers": int(servers),
                    "fitness_cost": round(cost, 4),
                    "avg_wait_minutes": round(avg_wait, 4),
                    "utilization_pct": round(utilization, 2),
                    "productivity_per_hour": round(productivity, 4),
                }
            )

        evaluated.sort(key=lambda item: item[1])

        # Seleccionamos los mejores individuos como padres.
        parents = [item[0] for item in evaluated[: max(2, population_size // 3)]]

        new_population = []
        while len(new_population) < population_size:
            p1, p2 = rng.choice(parents, size=2, replace=True)
            child = int(round((p1 + p2) / 2))

            # Mutación: cambia ligeramente la cantidad de servidores.
            if rng.random() < mutation_rate:
                child += int(rng.choice([-1, 1]))

            child = max(min_servers, min(max_servers, child))
            new_population.append(child)

        population = np.array(new_population)

    return pd.DataFrame(records)


def get_best_genetic_solution(optimization_df: pd.DataFrame) -> dict:
    """Obtiene la mejor solución encontrada por el algoritmo genético."""

    if optimization_df.empty:
        return {}

    best_row = optimization_df.sort_values("fitness_cost").iloc[0]
    return best_row.to_dict()
