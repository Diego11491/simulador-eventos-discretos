# Manual técnico del proyecto

## 1. Objetivo

El sistema simula procesos de atención y producción mediante simulación de eventos discretos. Permite comparar configuraciones de recursos y analizar indicadores como espera, colas, utilización y productividad.

## 2. Arquitectura general

```text
Interfaz / Consola
        ↓
SimulationConfig
        ↓
Predicción de demanda opcional
        ↓
Motor SimPy
        ↓
Escenario seleccionado
        ↓
Réplicas de simulación
        ↓
Comparación de servidores
        ↓
Optimización genética opcional
        ↓
Estadísticas
        ↓
CSV / Excel / PNG
        ↓
Power BI
```

## 3. Archivos principales

- `config.py`: guarda los parámetros del experimento.
- `generic_flow.py`: lógica común para escenarios con varias etapas.
- `bank.py`, `hospital.py`, `factory.py`, `call_center.py`, `supermarket.py`, `printing.py`: escenarios.
- `engine.py`: crea el ambiente de SimPy y ejecuta una corrida.
- `experiments.py`: ejecuta réplicas y compara servidores.
- `demand_prediction.py`: predicción simple de demanda con NumPy.
- `genetic_optimizer.py`: algoritmo genético básico.
- `statistics.py`: métricas y recomendación.
- `exporter.py`: CSV y Excel.
- `charts.py`: gráficos PNG.
- `main_window.py`: interfaz gráfica.

## 4. Cómo explicar SimPy

SimPy usa procesos y recursos. Un recurso limitado puede ser un cajero, médico, operador o máquina.

```python
with resource.request() as request:
    yield request
```

Si el recurso está libre, la entidad pasa. Si está ocupado, espera en cola.

```python
yield self.env.timeout(service_minutes)
```

Esto representa el tiempo de atención.

## 5. Por qué es simulación discreta

Porque el sistema cambia por eventos puntuales: llegada, espera, inicio de atención, fin de atención y salida.
