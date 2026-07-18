# Instrucciones para actualizar el proyecto anterior

## Opción recomendada

Usar esta carpeta completa como nueva versión del proyecto.

## Opción manual

Reemplazar estos archivos:

```text
run_cli.py
run_gui.py
requirements.txt
src/simulation/config.py
src/simulation/engine.py
src/simulation/experiments.py
src/simulation/montecarlo.py
src/analytics/statistics.py
src/analytics/charts.py
src/exporters/exporter.py
src/workflows/simulation_workflow.py
src/ui/main_window.py
src/simulation/scenarios/bank.py
src/simulation/scenarios/printing.py
```

Agregar estos archivos nuevos:

```text
src/simulation/scenarios/generic_flow.py
src/simulation/scenarios/hospital.py
src/simulation/scenarios/factory.py
src/simulation/scenarios/call_center.py
src/simulation/scenarios/supermarket.py
src/ml/demand_prediction.py
src/optimization/genetic_optimizer.py
```
