"""Ejecución por consola del sistema.

Este archivo sirve para probar rápidamente el motor de simulación sin abrir
la interfaz gráfica. También genera los mismos archivos que luego se pueden
usar en Power BI.

Cada ejecución crea una carpeta propia dentro de outputs/ para no sobrescribir
resultados anteriores.
"""

from datetime import datetime
from pathlib import Path

import pandas as pd

from src.simulation.config import SimulationConfig
from src.workflows.simulation_workflow import execute_full_simulation_workflow


def main() -> None:
    """Ejecuta una simulación completa desde consola."""

    # Configuración base para demostrar el sistema.
    # Puedes cambiar el escenario por:
    # banco, hospital, fabrica, call_center, supermercado, impresiones
    config = SimulationConfig(
        scenario="banco",
        arrivals_per_hour=30,
        service_mean_minutes=4,
        servers=2,
        duration_minutes=480,
        replications=50,
        seed=42,
        use_ml_prediction=True,
        use_genetic_optimization=True,
    )

    # Permite ver más columnas cuando se imprimen DataFrames en consola.
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 180)

    # Carpeta única para esta ejecución.
    # Así no se reemplazan los resultados anteriores.
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir = Path("outputs") / f"cli_{timestamp}_{config.scenario}"

    results = execute_full_simulation_workflow(
        config=config,
        output_dir=str(output_dir),
        min_servers=1,
        max_servers=6,
    )

    print("\n=== RESUMEN DE RÉPLICAS DE SIMULACIÓN ===")
    print(results.summary_df.head())

    print("\n=== COMPARACIÓN DE SERVIDORES ===")
    print(results.comparison_df)

    print("\n=== PREDICCIÓN DE DEMANDA ===")
    if results.demand_prediction_df.empty:
        print("Predicción de demanda no activada.")
    else:
        print(results.demand_prediction_df.tail())

    print("\n=== OPTIMIZACIÓN GENÉTICA ===")
    if results.genetic_optimization_df.empty:
        print("Optimización genética no activada.")
    else:
        print(results.genetic_optimization_df.head())

    print("\n=== RECOMENDACIÓN OPERATIVA ===")
    print(results.recommendation)

    print("\n=== CARPETA DE RESULTADOS ===")
    print(output_dir.resolve())

    print("\n=== ARCHIVOS GENERADOS ===")
    for name, path in results.paths.items():
        print(f"- {name}: {path}")


if __name__ == "__main__":
    main()