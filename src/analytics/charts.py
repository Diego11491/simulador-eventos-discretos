"""Generación de gráficos del sistema."""

from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg") 
import matplotlib.pyplot as plt
import pandas as pd


def plot_wait_by_replication(summary_df: pd.DataFrame, output_path: str) -> str:
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(summary_df["replication"], summary_df["avg_wait_minutes"], marker="o", linewidth=1)
    ax.set_title("Tiempo promedio de espera por réplica")
    ax.set_xlabel("Réplica de simulación")
    ax.set_ylabel("Espera promedio (minutos)")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(output_path, dpi=140)
    plt.close(fig)
    return output_path


def plot_server_wait_comparison(comparison_df: pd.DataFrame, output_path: str) -> str:
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(comparison_df["servers"], comparison_df["avg_wait_minutes_mean"])
    ax.set_title("Comparación de espera promedio por número de servidores")
    ax.set_xlabel("Número de servidores")
    ax.set_ylabel("Espera promedio estimada (minutos)")
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(output_path, dpi=140)
    plt.close(fig)
    return output_path


def plot_server_utilization_comparison(comparison_df: pd.DataFrame, output_path: str) -> str:
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(comparison_df["servers"], comparison_df["utilization_pct_mean"], marker="o", linewidth=2)
    ax.set_title("Utilización promedio por número de servidores")
    ax.set_xlabel("Número de servidores")
    ax.set_ylabel("Utilización promedio (%)")
    ax.set_ylim(0, 105)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(output_path, dpi=140)
    plt.close(fig)
    return output_path


def plot_genetic_optimization(optimization_df: pd.DataFrame, output_path: str) -> str:
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 5))
    best_by_generation = optimization_df.groupby("generation")["fitness_cost"].min().reset_index()
    ax.plot(best_by_generation["generation"], best_by_generation["fitness_cost"], marker="o", linewidth=2)
    ax.set_title("Evolución del algoritmo genético")
    ax.set_xlabel("Generación")
    ax.set_ylabel("Mejor costo fitness")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(output_path, dpi=140)
    plt.close(fig)
    return output_path


def generate_all_charts(
    summary_df: pd.DataFrame,
    comparison_df: pd.DataFrame,
    optimization_df: pd.DataFrame,
    output_dir: str = "outputs",
) -> dict[str, str]:
    """Genera todos los gráficos principales."""

    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    paths = {
        "espera_por_replica_png": str(output / "espera_por_replica.png"),
        "comparacion_espera_servidores_png": str(output / "comparacion_espera_servidores.png"),
        "utilizacion_servidores_png": str(output / "utilizacion_servidores.png"),
    }

    plot_wait_by_replication(summary_df, paths["espera_por_replica_png"])
    plot_server_wait_comparison(comparison_df, paths["comparacion_espera_servidores_png"])
    plot_server_utilization_comparison(comparison_df, paths["utilizacion_servidores_png"])

    if not optimization_df.empty:
        paths["optimizacion_genetica_png"] = str(output / "optimizacion_genetica.png")
        plot_genetic_optimization(optimization_df, paths["optimizacion_genetica_png"])

    return paths
