# Guion de exposición

Buenos días, profesor. Nuestro proyecto se titula **Sistema de Simulación de Eventos Discretos para Optimización de Recursos**.

El objetivo es simular procesos reales donde existen llegadas, colas, recursos limitados y salidas. Para esto usamos Python y SimPy como motor principal de simulación discreta.

El sistema permite elegir entre varios escenarios: banco, hospital, fábrica, call center, supermercado y empresa de impresiones. En cada escenario, las entidades pasan por etapas. Por ejemplo, en el banco el flujo es llegada, cola, caja y salida. En el hospital el flujo incluye recepción, triage, consultorio, laboratorio y farmacia.

El usuario ingresa parámetros como clientes por hora, tiempo promedio de atención, número de servidores, duración y réplicas de simulación. Con esos datos, el sistema genera entidades aleatorias, administra colas y registra tiempos de atención.

Los resultados principales son tiempo promedio de espera, cola promedio, cola máxima, utilización de recursos, productividad y entidades atendidas. Además, el sistema compara distintas cantidades de servidores para apoyar la toma de decisiones.

Como complemento, se implementó un módulo predictivo simple para estimar la demanda y un algoritmo genético básico para buscar una configuración conveniente de servidores. Estos módulos no reemplazan la simulación discreta, sino que la complementan.

Finalmente, los resultados se exportan a CSV y Excel para ser analizados en Power BI.
