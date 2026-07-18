"""Configuración central del sistema de simulación."""

from dataclasses import dataclass


SCENARIO_LABELS = {
    "banco": "Banco",
    "hospital": "Hospital",
    "fabrica": "Fábrica",
    "call_center": "Call Center",
    "supermercado": "Supermercado",
    "impresiones": "Empresa de Impresiones",
}


@dataclass(frozen=True)
class SimulationConfig:
    """Parámetros configurables de la simulación.

    Estos datos pueden venir desde consola o desde la interfaz gráfica.
    """

    scenario: str = "banco"
    arrivals_per_hour: float = 30.0
    service_mean_minutes: float = 4.0
    servers: int = 2
    duration_minutes: int = 480
    replications: int = 30
    seed: int = 42

    # Módulos complementarios.
    use_ml_prediction: bool = False
    use_genetic_optimization: bool = False

    def validate(self) -> None:
        """Valida los parámetros antes de ejecutar la simulación."""

        if self.scenario not in SCENARIO_LABELS:
            valid = ", ".join(SCENARIO_LABELS.keys())
            raise ValueError(f"Escenario inválido. Use uno de: {valid}")
        if self.arrivals_per_hour <= 0:
            raise ValueError("Las llegadas por hora deben ser mayores que cero.")
        if self.service_mean_minutes <= 0:
            raise ValueError("El tiempo promedio de atención debe ser mayor que cero.")
        if self.servers <= 0:
            raise ValueError("El número de servidores debe ser mayor que cero.")
        if self.duration_minutes <= 0:
            raise ValueError("La duración de la simulación debe ser mayor que cero.")
        if self.replications <= 0:
            raise ValueError("El número de réplicas debe ser mayor que cero.")
