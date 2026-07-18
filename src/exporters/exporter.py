"""Exportación de resultados para Excel, CSV y Power BI."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


def export_powerbi_dataset(
    detail_df: pd.DataFrame,
    queue_df: pd.DataFrame,
    summary_df: pd.DataFrame,
    comparison_df: pd.DataFrame,
    stage_df: pd.DataFrame,
    demand_prediction_df: pd.DataFrame,
    genetic_optimization_df: pd.DataFrame,
    output_dir: str = "outputs",
) -> dict[str, str]:
    """Exporta todos los resultados del sistema."""

    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    paths = {
        "detalle_entidades_csv": str(output / "detalle_entidades.csv"),
        "colas_tiempo_csv": str(output / "colas_tiempo.csv"),
        "resumen_corridas_csv": str(output / "resumen_corridas.csv"),
        "comparacion_servidores_csv": str(output / "comparacion_servidores.csv"),
        "detalle_etapas_csv": str(output / "detalle_etapas.csv"),
        "prediccion_demanda_csv": str(output / "prediccion_demanda.csv"),
        "optimizacion_genetica_csv": str(output / "optimizacion_genetica.csv"),
        "excel_powerbi": str(output / "simulacion_powerbi.xlsx"),
    }

    detail_df.to_csv(paths["detalle_entidades_csv"], index=False, encoding="utf-8-sig")
    queue_df.to_csv(paths["colas_tiempo_csv"], index=False, encoding="utf-8-sig")
    summary_df.to_csv(paths["resumen_corridas_csv"], index=False, encoding="utf-8-sig")
    comparison_df.to_csv(paths["comparacion_servidores_csv"], index=False, encoding="utf-8-sig")
    stage_df.to_csv(paths["detalle_etapas_csv"], index=False, encoding="utf-8-sig")
    demand_prediction_df.to_csv(paths["prediccion_demanda_csv"], index=False, encoding="utf-8-sig")
    genetic_optimization_df.to_csv(paths["optimizacion_genetica_csv"], index=False, encoding="utf-8-sig")

    with pd.ExcelWriter(paths["excel_powerbi"], engine="openpyxl") as writer:
        detail_df.to_excel(writer, sheet_name="detalle_entidades", index=False)
        queue_df.to_excel(writer, sheet_name="colas_tiempo", index=False)
        summary_df.to_excel(writer, sheet_name="resumen_corridas", index=False)
        comparison_df.to_excel(writer, sheet_name="comparacion_servidores", index=False)
        stage_df.to_excel(writer, sheet_name="detalle_etapas", index=False)
        demand_prediction_df.to_excel(writer, sheet_name="prediccion_demanda", index=False)
        genetic_optimization_df.to_excel(writer, sheet_name="optimizacion_genetica", index=False)

    return paths
