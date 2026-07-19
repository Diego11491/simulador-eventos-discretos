"""Escenario genérico de flujo por etapas.

Este archivo evita repetir código para hospital, fábrica, supermercado,
call center e impresiones. Cada escenario se define como una lista de etapas.
"""

from __future__ import annotations

import simpy
import numpy as np
import pandas as pd

from src.simulation.config import SimulationConfig


class GenericFlowScenario:
    """Simula un proceso compuesto por varias etapas secuenciales.

    Cada entidad pasa por todas las etapas en orden. En cada etapa puede existir
    cola si el recurso está ocupado.
    """

    scenario_name: str = "generic"
    entity_label: str = "entidad"
    stages: list[dict] = []

    def __init__(
        self,
        env: simpy.Environment,
        config: SimulationConfig,
        rng: np.random.Generator,
        replication: int,
    ) -> None:
        self.env = env
        self.config = config
        self.rng = rng
        self.replication = replication

        # Cada etapa se convierte en un recurso de SimPy.
        # La capacidad puede ser fija o depender del número de servidores.
        self.resources = {
            stage["name"]: simpy.Resource(
                env,
                capacity=self._resolve_capacity(stage.get("capacity", "servers")),
            )
            for stage in self.stages
        }

        self.records: list[dict] = []
        self.queue_samples: list[dict] = []
        self.stage_records: list[dict] = []
        self.generated_entities = 0
        self.total_service_time = 0.0
        self.generated_entities = 0
        self.total_service_time = 0.0
        self.controllable_service_time = 0.0

    def _resolve_capacity(self, capacity_definition) -> int:
        """Convierte la capacidad configurada en un número entero."""

        if capacity_definition == "servers":
            return max(1, self.config.servers)
        return max(1, int(capacity_definition))

    def run(self) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
        """Ejecuta el escenario completo."""

        self.env.process(self._arrival_process())
        self.env.process(self._monitor_queues())
        self.env.run()

        detail_df = pd.DataFrame(self.records)
        queue_df = pd.DataFrame(self.queue_samples)

        # solo se consideran las etapas cuya capacidad depende de los
        # recursos configurados por el usuario.
        controllable_capacity = 0.0

        for stage in self.stages:
            stage_name = stage["name"]
            capacity_definition = stage.get("capacity", "servers")

            if capacity_definition == "servers":
                resource = self.resources[stage_name]
                controllable_capacity += resource.capacity * self.config.duration_minutes

        # Si por algún motivo el escenario no tiene etapas controlables,
        # usamos la capacidad total como respaldo.
        if controllable_capacity <= 0:
            controllable_capacity = sum(
                resource.capacity * self.config.duration_minutes
                for resource in self.resources.values()
            )

        metadata = {
            "generated_entities": self.generated_entities,
            "total_service_time": self.controllable_service_time,
            "total_process_service_time": self.total_service_time,
            "resource_capacity_minutes": controllable_capacity,
            "stage_records": pd.DataFrame(self.stage_records),
        }

        return detail_df, queue_df, metadata

    def _arrival_process(self):
        """Genera entidades usando una distribución exponencial.

        Esta distribución es común en procesos de colas porque modela llegadas
        aleatorias alrededor de una tasa promedio.
        """

        while self.env.now < self.config.duration_minutes:
            interarrival = self.rng.exponential(60 / self.config.arrivals_per_hour)
            yield self.env.timeout(interarrival)

            if self.env.now > self.config.duration_minutes:
                break

            self.generated_entities += 1
            entity_id = self.generated_entities
            self.env.process(self._entity_process(entity_id))

    def _entity_process(self, entity_id: int):
        """Ciclo completo de una entidad dentro del proceso."""

        arrival_time = self.env.now
        total_wait = 0.0
        total_service = 0.0
        first_service_start: float | None = None

        for stage in self.stages:
            stage_name = stage["name"]
            mean_multiplier = float(stage.get("mean_multiplier", 1.0))
            service_mean = self.config.service_mean_minutes * mean_multiplier

            resource = self.resources[stage_name]

            # La entidad solicita el recurso de la etapa.
            # Si el recurso está ocupado, SimPy la deja esperando en cola.
            with resource.request() as request:
                request_time = self.env.now
                yield request

                stage_start = self.env.now
                if first_service_start is None:
                    first_service_start = stage_start

                wait_stage = stage_start - request_time
                total_wait += wait_stage

                # Tiempo de atención aleatorio para la etapa.
                service_minutes = self.rng.exponential(service_mean)
                total_service += service_minutes
                self.total_service_time += service_minutes
                
                # Para la utilización operativa solo contamos las etapas
                # controladas por el número de recursos configurado.
                # Ejemplo: operadores, cajeros, médicos o estaciones.
                # No contamos etapas casi ilimitadas como IVR.
                if stage.get("capacity", "servers") == "servers":
                    self.controllable_service_time += service_minutes

                yield self.env.timeout(service_minutes)

                stage_end = self.env.now

                # Registro por etapa para análisis más detallado.
                self.stage_records.append(
                    {
                        "replication": self.replication,
                        "scenario": self.scenario_name,
                        "entity_id": entity_id,
                        "stage": stage_name,
                        "stage_start": round(stage_start, 4),
                        "stage_end": round(stage_end, 4),
                        "stage_wait_minutes": round(wait_stage, 4),
                        "stage_service_minutes": round(service_minutes, 4),
                        "servers": self.config.servers,
                    }
                )

        departure_time = self.env.now
        system_minutes = departure_time - arrival_time

        self.records.append(
            {
                "replication": self.replication,
                "scenario": self.scenario_name,
                "entity_type": self.entity_label,
                "entity_id": entity_id,
                "arrival_time": round(arrival_time, 4),
                "service_start_time": round(first_service_start, 4) if first_service_start is not None else None,
                "departure_time": round(departure_time, 4),
                "wait_minutes": round(total_wait, 4),
                "service_minutes": round(total_service, 4),
                "system_minutes": round(system_minutes, 4),
                "server_name": "flujo_multietapa",
                "servers": self.config.servers,
                "arrivals_per_hour": self.config.arrivals_per_hour,
                "service_mean_minutes": self.config.service_mean_minutes,
                "duration_minutes": self.config.duration_minutes,
            }
        )

    def _monitor_queues(self):
        """Mide las colas de todas las etapas minuto a minuto."""

        while self.env.now <= self.config.duration_minutes:
            for stage_name, resource in self.resources.items():
                self.queue_samples.append(
                    {
                        "replication": self.replication,
                        "scenario": self.scenario_name,
                        "time_minute": round(self.env.now, 4),
                        "stage": stage_name,
                        "queue_length": len(resource.queue),
                        "busy_servers": resource.count,
                        "available_servers": resource.capacity - resource.count,
                        "servers": self.config.servers,
                    }
                )
            yield self.env.timeout(1)
