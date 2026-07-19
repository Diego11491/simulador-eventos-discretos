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
    """Genera un gráfico oscuro de espera promedio por recursos.

    El objetivo es que el gráfico sea legible dentro de la app y funcione
    como una vista ejecutiva rápida durante la exposición.
    """

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    df = comparison_df.copy()
    df = df.sort_values("servers")

    servers = df["servers"].astype(int).tolist()
    waits = df["avg_wait_minutes_mean"].astype(float).tolist()

    fig, ax = plt.subplots(figsize=(10.8, 4.8), facecolor="#0B1220")
    ax.set_facecolor("#0B1220")

    bars = ax.bar(
        servers,
        waits,
        color="#14B8A6",
        edgecolor="#5EEAD4",
        linewidth=1.4,
        width=0.55,
    )

    ax.set_title(
        "Espera promedio según recursos disponibles",
        color="#FFFFFF",
        fontsize=15,
        fontweight="bold",
        pad=16,
    )

    ax.set_xlabel("Recursos disponibles", color="#CBD5E1", fontsize=12, labelpad=10)
    ax.set_ylabel("Espera promedio (min)", color="#CBD5E1", fontsize=12, labelpad=10)

    ax.set_xticks(servers)

    if len(servers) == 1:
        ax.set_xlim(servers[0] - 0.6, servers[0] + 0.6)
    else:
        ax.set_xlim(min(servers) - 0.6, max(servers) + 0.6)

    ax.tick_params(axis="x", colors="#CBD5E1", labelsize=11)
    ax.tick_params(axis="y", colors="#CBD5E1", labelsize=11)

    ax.grid(True, axis="y", alpha=0.22, color="#94A3B8")

    for spine in ax.spines.values():
        spine.set_color("#334155")

    max_wait = max(waits) if waits else 0

    if max_wait > 0:
        ax.set_ylim(0, max_wait * 1.22)

    # Etiquetas grandes y con fondo para que no se pierdan.
    for bar, wait in zip(bars, waits):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + (max_wait * 0.03 if max_wait > 0 else 0.5),
            f"{wait:.2f} min",
            ha="center",
            va="bottom",
            color="#FFFFFF",
            fontsize=11,
            fontweight="bold",
            bbox={
                "boxstyle": "round,pad=0.25",
                "facecolor": "#111C2B",
                "edgecolor": "#5EEAD4",
                "alpha": 0.95,
            },
        )

    if max_wait > 60:
        ax.text(
            0.98,
            0.92,
            "Alta espera = posible saturación",
            transform=ax.transAxes,
            ha="right",
            va="center",
            color="#FBBF24",
            fontsize=11,
            fontweight="bold",
            bbox={
                "boxstyle": "round,pad=0.35",
                "facecolor": "#2D1F0E",
                "edgecolor": "#F59E0B",
                "alpha": 0.95,
            },
        )

    fig.tight_layout()
    fig.savefig(output_path, dpi=180, facecolor=fig.get_facecolor())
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
