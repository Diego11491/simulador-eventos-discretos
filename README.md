# Sistema Profesional de Simulación de Eventos Discretos

Proyecto universitario desarrollado en **Python** para simular procesos de atención y producción mediante **SimPy**.

El sistema permite seleccionar escenarios, ingresar parámetros desde una interfaz gráfica, ejecutar réplicas de simulación, calcular estadísticas operativas, comparar configuraciones de servidores, aplicar una optimización genética básica, usar una predicción simple de demanda, exportar resultados a CSV/Excel y generar gráficos para Power BI.

## Escenarios implementados

1. Banco: llegada → cola → caja → salida.
2. Hospital: recepción → triage → consultorio → laboratorio → farmacia → salida.
3. Fábrica: materia prima → corte → ensamblaje → control de calidad → empaque → salida.
4. Call Center: llamada → IVR → operador → supervisor → fin.
5. Supermercado: ingreso → carrito → caja → empaque → salida.
6. Empresa de impresiones: pedido → diseño → aprobación → impresión → secado → laminado → control de calidad → entrega.

## Herramientas utilizadas

| Herramienta | Uso |
|---|---|
| Python | Lenguaje principal |
| SimPy | Motor de simulación discreta |
| NumPy | Aleatoriedad, predicción y algoritmo genético |
| Pandas | Organización de datos |
| Matplotlib | Gráficos |
| OpenPyXL | Excel para Power BI |
| PySide6 / Qt Designer | Interfaz gráfica |
| Power BI | Dashboard externo |

## Instalación

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
```

## Ejecutar por consola

```bash
python run_cli.py
```

## Ejecutar interfaz gráfica

```bash
python run_gui.py
```

## Archivos generados

En `outputs/`:

```text
detalle_entidades.csv
colas_tiempo.csv
resumen_corridas.csv
comparacion_servidores.csv
detalle_etapas.csv
optimizacion_genetica.csv
prediccion_demanda.csv
simulacion_powerbi.xlsx
espera_por_replica.png
comparacion_espera_servidores.png
utilizacion_servidores.png
optimizacion_genetica.png
```

## Enfoque académico

El enfoque principal del proyecto es la **simulación de eventos discretos**. Las réplicas de simulación se usan para estabilizar resultados. La predicción de demanda y la optimización genética son módulos complementarios.
