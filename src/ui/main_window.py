"""Interfaz gráfica del simulador.

Mejoras incluidas:
- La simulación ya no bloquea la ventana.
- Se usa QThread para ejecutar el proceso pesado en segundo plano.
- Se mejora el diseño visual.
- Las tablas ajustan mejor sus columnas.
- Las celdas ya no quedan seleccionadas en azul.
- Cada ejecución crea su propia carpeta de resultados.
- El botón de resultados abre directamente la carpeta generada.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QObject, QThread, QUrl, Signal, Slot, Qt, QTimer
from PySide6.QtGui import QDesktopServices, QPixmap
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QProgressBar,
    QSpinBox,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from src.simulation.config import SCENARIO_LABELS, SimulationConfig
from src.ui.theme import APP_STYLESHEET
from src.workflows.simulation_workflow import execute_full_simulation_workflow


class SimulationWorker(QObject):
    """Worker que ejecuta la simulación en segundo plano.

    Esta clase evita que la interfaz se congele. La simulación puede tardar
    porque ejecuta réplicas, compara servidores, exporta archivos y genera gráficos.
    """

    finished = Signal(object)
    failed = Signal(str)

    def __init__(
        self,
        config: SimulationConfig,
        output_dir: str,
        min_servers: int,
        max_servers: int,
    ) -> None:
        super().__init__()
        self.config = config
        self.output_dir = output_dir
        self.min_servers = min_servers
        self.max_servers = max_servers

    @Slot()
    def run(self) -> None:
        """Ejecuta el flujo completo de simulación.

        Esta función se ejecuta dentro de un QThread, no en el hilo principal
        de la interfaz. Por eso la ventana no se queda congelada.
        """

        try:
            results = execute_full_simulation_workflow(
                config=self.config,
                output_dir=self.output_dir,
                min_servers=self.min_servers,
                max_servers=self.max_servers,
            )
            self.finished.emit(results)

        except Exception as exc:
            self.failed.emit(str(exc))


class MainWindow(QMainWindow):
    """Ventana principal del sistema."""

    def __init__(self) -> None:
        super().__init__()

        self.setWindowTitle("SIMULADOR DE EVENTOS DISCRETOS")
        self.resize(1280, 720)
        self.setMinimumSize(1000, 650)
        self.setStyleSheet(APP_STYLESHEET)

        # Carpeta base donde se guardarán todas las ejecuciones.
        self.base_output_dir = "outputs"

        # Esta ruta cambia en cada ejecución.
        self.output_dir = "outputs"

        self.last_results = None

        # Referencias necesarias para que Python no elimine el hilo mientras trabaja.
        self.worker_thread: QThread | None = None
        self.worker: SimulationWorker | None = None

        self._build_widgets()
        self._build_layout()
        self._connect_events()

    def _build_widgets(self) -> None:
        """Crea todos los componentes visuales de la interfaz."""

        self.title_label = QLabel("SIMULADOR DE EVENTOS DISCRETOS")
        self.title_label.setObjectName("titleLabel")
        self.title_label.setAlignment(Qt.AlignCenter)

        self.subtitle_label = QLabel(
            "Modelado de procesos con colas, recursos limitados, réplicas de simulación, "
            "predicción de demanda, optimización y exportación para Power BI."
        )
        self.subtitle_label.setObjectName("subtitleLabel")
        self.subtitle_label.setWordWrap(True)
        self.subtitle_label.setAlignment(Qt.AlignCenter)

        self.scenario_combo = QComboBox()

        # Mostramos nombres amigables, pero internamente guardamos la clave técnica.
        # Ejemplo: visualmente dice "Banco", pero internamente usa "banco".
        for key, label in SCENARIO_LABELS.items():
            self.scenario_combo.addItem(label, userData=key)

        self.arrivals_input = QDoubleSpinBox()
        self.arrivals_input.setRange(1, 10000)
        self.arrivals_input.setValue(30)
        self.arrivals_input.setDecimals(2)
        self.arrivals_input.setSuffix(" entidades/hora")

        self.service_input = QDoubleSpinBox()
        self.service_input.setRange(0.1, 1000)
        self.service_input.setValue(4)
        self.service_input.setDecimals(2)
        self.service_input.setSuffix(" min")

        self.servers_input = QSpinBox()
        self.servers_input.setRange(1, 100)
        self.servers_input.setValue(2)

        self.duration_input = QSpinBox()
        self.duration_input.setRange(1, 100000)
        self.duration_input.setValue(480)
        self.duration_input.setSuffix(" min")

        self.replications_input = QSpinBox()
        self.replications_input.setRange(1, 500)
        self.replications_input.setValue(30)

        self.seed_input = QSpinBox()
        self.seed_input.setRange(1, 999999)
        self.seed_input.setValue(42)

        self.ml_checkbox = QCheckBox("Usar predicción de demanda")
        self.ga_checkbox = QCheckBox("Usar optimización genética")

        self.run_button = QPushButton("EJECUTAR SIMULACIÓN")
        self.run_button.setMinimumHeight(44)

        self.output_button = QPushButton("ABRIR CARPETA DE RESULTADOS")
        self.output_button.setEnabled(False)
        self.output_button.setMinimumHeight(44)
        #Segunda vista
        self.results_title_label = QLabel("RESULTADOS DE LA SIMULACIÓN")
        self.results_title_label.setObjectName("titleLabel")
        self.results_title_label.setAlignment(Qt.AlignCenter)
        self.results_context_label = QLabel(
            "Los resultados de la ultima ejecusión se muestran en esta pantalla.")
        self.results_context_label.setObjectName("subtitleLabel")
        self.results_context_label.setAlignment(Qt.AlignCenter)
        self.results_context_label.setWordWrap(True)

        self.chart_label = QLabel("Gráficos de la simulación")
        self.chart_label.setAlignment(Qt.AlignCenter)
        self.chart_label.setWordWrap(True)
        self.chart_label.setMinimumHeight(220)
        
        self.new_simulation_button = QPushButton("NUEVA SIMULACIÓN") #Regreso a la pantallas de parametros
        self.new_simulation_button.setMinimumHeight(44)

        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)

        self.status_label = QLabel("Listo para ejecutar la simulación.")
        self.status_label.setWordWrap(True)

        self.summary_table = QTableWidget()
        self.summary_table.setColumnCount(2)
        self.summary_table.setHorizontalHeaderLabels(["Indicador", "Valor"])
        self.summary_table.setAlternatingRowColors(True)
        self.summary_table.verticalHeader().setVisible(False)
        self.summary_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.summary_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)

        self.comparison_table = QTableWidget()
        self.comparison_table.setColumnCount(4)
        self.comparison_table.setHorizontalHeaderLabels(
           ["Recursos", "Espera promedio", "Utilización", "Productividad por hora"]
       )
        self.comparison_table.setAlternatingRowColors(True)
        self.comparison_table.verticalHeader().setVisible(False)
        self.comparison_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        # Evita que las celdas queden resaltadas en azul al hacer clic.
        # Esto mejora la presentación visual para exposición.
        for table in (self.summary_table, self.comparison_table):
            table.setSelectionMode(QAbstractItemView.NoSelection)
            table.setEditTriggers(QAbstractItemView.NoEditTriggers)
            table.setFocusPolicy(Qt.NoFocus)

        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)
        self.log_box.setMinimumHeight(150)

    def _build_layout(self) -> None:
        """Organiza las vistas de la pantalla"""
        #vista 1

        header_layout = QVBoxLayout()
        header_layout.addWidget(self.title_label)
        header_layout.addWidget(self.subtitle_label)

        parameters_box = QGroupBox("Parámetros de entrada")

        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignLeft)
        form.setFormAlignment(Qt.AlignTop)
        form.setHorizontalSpacing(25)
        form.setVerticalSpacing(14)

        form.addRow("Escenario:", self.scenario_combo)
        form.addRow("Clientes/Pedidos por hora:", self.arrivals_input)
        form.addRow("Tiempo promedio:", self.service_input)
        form.addRow("Recursos máximos a evaluar:", self.servers_input)
        form.addRow("Duración simulación:", self.duration_input)
        form.addRow("Réplicas de simulación:", self.replications_input)
        form.addRow("Semilla aleatoria:", self.seed_input)
        form.addRow("", self.ml_checkbox)
        form.addRow("", self.ga_checkbox)

        parameters_box.setLayout(form)
        parameters_box.setMinimumWidth(620)
        parameters_box.setMaximumWidth(760)

        configuration_buttons_layout = QVBoxLayout()
        configuration_buttons_layout.setSpacing(10)
        configuration_buttons_layout.addWidget(self.run_button)
        configuration_buttons_layout.addWidget(self.progress_bar)
        configuration_buttons_layout.addWidget(self.status_label)
        note_label = QLabel(
            "El enfoque principal es la simulación de eventos discretos. "
            "La predicción de demanda y la optimización genética son "
            "módulos complementarios."
        )
        note_label.setWordWrap(True)
        note_label.setAlignment(Qt.AlignCenter)
        note_label.setMaximumWidth(760)

        configuration_layout = QVBoxLayout()
        configuration_layout.setContentsMargins(50, 25, 50, 30)
        configuration_layout.setSpacing(15)
        configuration_layout.addLayout(header_layout)
        configuration_layout.addWidget(
            parameters_box,
            0,
            Qt.AlignCenter,
        )
        configuration_layout.addLayout(configuration_buttons_layout)
        configuration_layout.addWidget(
            note_label,
            0,
            Qt.AlignCenter,
        )
        configuration_layout.addStretch()
        self.config_page = QWidget()
        self.config_page.setLayout(configuration_layout)

        #vista Resultados Simulacion
        results_header_layout = QVBoxLayout()
        results_header_layout.setSpacing(2)
        results_header_layout.addWidget(
            self.results_title_label
        )
        results_header_layout.addWidget(
            self.results_context_label
        )
        #Primer cuadrante
        summary_box = QGroupBox("Resumen ejecutivo")
        summary_layout = QVBoxLayout()
        summary_layout.addWidget(self.summary_table)
        summary_box.setLayout(summary_layout)
        summary_box.setMinimumWidth(270)

        #segundo cuadrante

        chart_box = QGroupBox(
            "Tiempo de espera según recursos disponibles"
        )
        chart_layout = QVBoxLayout()
        chart_layout.addWidget(self.chart_label)
        chart_box.setLayout(chart_layout)
        chart_box.setMinimumWidth(270)

        #tercer cuadrante
        comparison_box = QGroupBox("Análisis de capacidad por recursos")
        comparison_layout = QVBoxLayout()
        comparison_layout.addWidget(
            self.comparison_table
        )
        comparison_box.setLayout(comparison_layout)
        comparison_box.setMinimumWidth(210)
        
        #cuarto cuadrante
        recommendation_box = QGroupBox("Recomendación y archivos generados")
        recommendation_layout = QVBoxLayout()
        recommendation_layout.addWidget(self.log_box)
        recommendation_box.setLayout(
            recommendation_layout
        )
        recommendation_box.setMinimumWidth(210)

        #Distribución 2*2

        results_grid_layout = QGridLayout()
        results_grid_layout.setHorizontalSpacing(12)
        results_grid_layout.setVerticalSpacing(10)
        results_grid_layout.addWidget(
            summary_box, 
            0,
            0,
        )

        results_grid_layout.addWidget(
            chart_box, 
            0,
            1,
        )
        results_grid_layout.addWidget(
            comparison_box, 
            1,
            0,
        )
        results_grid_layout.addWidget(
            recommendation_box, 
            1,
            1,
        )

        results_grid_layout.setColumnStretch(0, 1)
        results_grid_layout.setColumnStretch(1, 1)

        results_grid_layout.setRowStretch(0, 5)
        results_grid_layout.setRowStretch(1, 4)

        #Botones
        results_buttons_layout = QHBoxLayout()
        results_buttons_layout.setSpacing(12)
        results_buttons_layout.addWidget(
            self.new_simulation_button,
            1,
        )
        results_buttons_layout.addWidget(
            self.output_button,
            1,
        )

        ##
        results_layout = QVBoxLayout()
        results_layout.setContentsMargins(50, 25, 50, 30)
        results_layout.setSpacing(8)
        results_layout.addLayout(
            results_header_layout
        )
        results_layout.addLayout(
            results_grid_layout,
            1,
        )
        results_layout.addLayout(
            results_buttons_layout
        )
        self.results_page = QWidget()
        self.results_page.setLayout(results_layout)
        #contenido de las vistas
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.addWidget(self.config_page)
        self.stacked_widget.addWidget(self.results_page)
        #parameteros de la ventana
        self.stacked_widget.setCurrentWidget(self.config_page)
        self.setCentralWidget(self.stacked_widget)
        
    def _connect_events(self) -> None:
        """Conecta botones con funciones."""

        self.run_button.clicked.connect(self.run_simulation)
        self.output_button.clicked.connect(self.open_output_folder)
        self.new_simulation_button.clicked.connect(
            self._go_to_config_page
            )
        self.ga_checkbox.stateChanged.connect(self._show_ga_warning)
    
    def _go_to_config_page(self) -> None:
        """Regresa a la pantalla de configuración."""

        self.stacked_widget.setCurrentWidget(self.config_page)

        self.status_label.setText(
            "Puede modificar los parámetros y ejecutar una nueva simulación."
        )

    def _show_configuration_page(self) -> None:
        """Regresa a la pantalla de configuración."""

        self.stacked_widget.setCurrentWidget(self.config_page)

        self.status_label.setText(
            "Puede modificar los parámetros y ejecutar una nueva simulación."
        )      

    def _show_ga_warning(self, _state: int = 0) -> None:
        """Advierte que la optimización genética puede tardar más."""

        if self.ga_checkbox.isChecked():
            self.status_label.setText(
                "Optimización genética activada. La simulación puede tardar más "
                "porque evaluará varias configuraciones."
            )
        else:
            self.status_label.setText("Listo para ejecutar la simulación.")

    def _build_config_from_inputs(self) -> SimulationConfig:
        """Convierte los datos de la interfaz en una configuración de simulación."""

        scenario_key = self.scenario_combo.currentData()

        return SimulationConfig(
            scenario=scenario_key,
            arrivals_per_hour=float(self.arrivals_input.value()),
            service_mean_minutes=float(self.service_input.value()),
            servers=int(self.servers_input.value()),
            duration_minutes=int(self.duration_input.value()),
            replications=int(self.replications_input.value()),
            seed=int(self.seed_input.value()),
            use_ml_prediction=self.ml_checkbox.isChecked(),
            use_genetic_optimization=self.ga_checkbox.isChecked(),
        )

    def _create_output_dir_for_run(self, config: SimulationConfig) -> str:
        """Crea una carpeta única por cada ejecución.

        Esto evita que los CSV, Excel y gráficos se sobreescriban.
        Ejemplo:
            outputs/ejecucion_20260718_191500_banco/
        """

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        folder_name = f"ejecucion_{timestamp}_{config.scenario}"

        output_path = Path(self.base_output_dir) / folder_name
        output_path.mkdir(parents=True, exist_ok=True)

        return str(output_path)

    def run_simulation(self) -> None:
        """Inicia la simulación sin congelar la interfaz."""

        config = self._build_config_from_inputs()

        # Cada ejecución tendrá su propia carpeta de resultados.
        # Así no se sobreescriben los CSV, Excel ni gráficos anteriores.
        self.output_dir = self._create_output_dir_for_run(config)

        self._set_running_state(True)

        # Barra indeterminada: indica que el proceso está trabajando aunque no sepamos porcentaje exacto.
        self.progress_bar.setRange(0, 0)
        self.progress_bar.setVisible(True)

        self.status_label.setText("Ejecutando simulación en segundo plano...")
        self.log_box.setText(
            "La simulación está en proceso. Puede tardar unos segundos según las réplicas "
            "y los módulos activados."
        )

        max_servers = config.servers

        self.worker_thread = QThread()
        self.worker = SimulationWorker(
            config=config,
            output_dir=self.output_dir,
            min_servers=1,
            max_servers=max_servers,
        )

        self.worker.moveToThread(self.worker_thread)

        self.worker_thread.started.connect(self.worker.run)

        self.worker.finished.connect(self._on_simulation_finished)
        self.worker.failed.connect(self._on_simulation_failed)

        self.worker.finished.connect(self.worker_thread.quit)
        self.worker.failed.connect(self.worker_thread.quit)

        self.worker.finished.connect(self.worker.deleteLater)
        self.worker.failed.connect(self.worker.deleteLater)

        self.worker_thread.finished.connect(self.worker_thread.deleteLater)
        self.worker_thread.finished.connect(self._on_worker_thread_finished)

        self.worker_thread.start()

    @Slot()
    def _on_worker_thread_finished(self) -> None:
        """Limpia referencias cuando termina el hilo."""

        self.worker_thread = None
        self.worker = None

    @Slot(object)
    def _on_simulation_finished(self, results) -> None:
        """Muestra la segunda vista cuando termina la simulación."""

        self.last_results = results

        # Actualizamos las tablas y la recomendación.
        self._fill_summary_table()
        self._fill_comparison_table()
        self._show_log()

            # Mostramos un resumen de los parámetros utilizados.
        if not results.summary_df.empty:
            first_row = results.summary_df.iloc[0]

            scenario_key = str(first_row["scenario"])
            scenario_name = SCENARIO_LABELS.get(
                scenario_key,
                scenario_key,
            )

            duration = int(first_row["duration_minutes"])
            servers = int(first_row["servers"])
            replications = len(results.summary_df)

            self.results_context_label.setText(
                f"Escenario: {scenario_name}  |  "
                f"Duración: {duration} minutos  |  "
                f"Recursos evaluados: 1 a {servers}  |  "
                f"Réplicas: {replications}"
            )

        self.output_button.setEnabled(True)

        self.status_label.setText(
            "Simulación finalizada correctamente."
        )

        self._set_running_state(False)

        # Cambiamos automáticamente a la segunda vista.
        self.stacked_widget.setCurrentWidget(
            self.results_page
            )
        QTimer.singleShot(
            0,
            self._show_wait_comparison_chart,
        )

    @Slot(str)
    def _on_simulation_failed(self, error_message: str) -> None:
        """Muestra un error si la simulación falla."""

        self._set_running_state(False)
        self.status_label.setText("Ocurrió un error durante la simulación.")
        self.log_box.setText(f"Error durante la simulación:\n{error_message}")

        QMessageBox.critical(
            self,
            "Error",
            f"Ocurrió un error durante la simulación:\n{error_message}",
        )
    
    def _format_number(self, value, decimals: int = 2) -> str:
        """Formatea números para que se entiendan mejor en pantalla.

        Evita mostrar valores técnicos con demasiados decimales.
        """

        try:
            return f"{float(value):.{decimals}f}"
        except Exception:
            return str(value)

    def _set_running_state(self, is_running: bool) -> None:
        """Activa o desactiva controles mientras corre la simulación."""

        self.run_button.setEnabled(not is_running)
        self.scenario_combo.setEnabled(not is_running)
        self.arrivals_input.setEnabled(not is_running)
        self.service_input.setEnabled(not is_running)
        self.servers_input.setEnabled(not is_running)
        self.duration_input.setEnabled(not is_running)
        self.replications_input.setEnabled(not is_running)
        self.seed_input.setEnabled(not is_running)
        self.ml_checkbox.setEnabled(not is_running)
        self.ga_checkbox.setEnabled(not is_running)

        if not is_running:
            self.progress_bar.setVisible(False)
            self.progress_bar.setRange(0, 1)
            self.progress_bar.setValue(1)

    def _fill_summary_table(self) -> None:

        if self.last_results is None or self.last_results.executive_summary_df.empty:
            self.summary_table.setRowCount(0)
            return

        data = self.last_results.executive_summary_df.iloc[0].to_dict()

        rows = [
            (
                "Entidades atendidas promedio",
                f"{self._format_number(data.get('served_entities_mean', 0), 0)} entidades",
            ),
            (
                "Espera promedio",
                f"{self._format_number(data.get('avg_wait_minutes_mean', 0), 2)} min",
            ),
            (
                "Espera máxima",
                f"{self._format_number(data.get('avg_wait_minutes_max', 0), 2)} min",
            ),
            (
                "Tiempo total en sistema",
                f"{self._format_number(data.get('avg_system_minutes_mean', 0), 2)} min",
            ),
            (
                "Cola promedio",
                f"{self._format_number(data.get('avg_queue_length_mean', 0), 2)} entidades",
            ),
            (
                "Cola máxima",
                f"{self._format_number(data.get('max_queue_length_max', 0), 0)} entidades",
            ),
            (
                "Utilización promedio",
                f"{self._format_number(data.get('utilization_pct_mean', 0), 2)}%",
            ),
            (
                "Productividad por hora",
                f"{self._format_number(data.get('productivity_per_hour_mean', 0), 2)} ent/h",
            ),
        ]

        self.summary_table.setRowCount(len(rows))

        for row_index, (label, value) in enumerate(rows):
            label_item = QTableWidgetItem(label)
            value_item = QTableWidgetItem(value)

            label_item.setToolTip(label)
            value_item.setTextAlignment(Qt.AlignCenter)

            self.summary_table.setItem(row_index, 0, label_item)
            self.summary_table.setItem(row_index, 1, value_item)

        self.summary_table.clearSelection()
        self.summary_table.resizeRowsToContents()
        self.summary_table.scrollToTop()
        
    def _fill_comparison_table(self) -> None:
        """Llena la tabla comparativa de recursos con formato ejecutivo."""

        if self.last_results is None or self.last_results.comparison_df.empty:
            self.comparison_table.setRowCount(0)
            return

        df = self.last_results.comparison_df.copy()
        self.comparison_table.setRowCount(len(df))

        for table_row, (_, row) in enumerate(df.iterrows()):
            values = [
                f"{int(row['servers'])}",
                f"{self._format_number(row['avg_wait_minutes_mean'], 2)} min",
                f"{self._format_number(row['utilization_pct_mean'], 2)}%",
                f"{self._format_number(row['productivity_per_hour_mean'], 2)} ent/h",
            ]

            for col_index, value in enumerate(values):
                item = QTableWidgetItem(value)
                item.setTextAlignment(Qt.AlignCenter)
                self.comparison_table.setItem(table_row, col_index, item)

        self.comparison_table.clearSelection()
        self.comparison_table.resizeRowsToContents()
        self.comparison_table.scrollToTop()

    def _build_saturation_message(self) -> str:
        """Genera una alerta si la configuración parece saturada.

        Esto ayuda a explicar que el simulador no solo calcula, sino que también
        permite interpretar si el sistema tiene capacidad suficiente.
        """

        if self.last_results is None or self.last_results.executive_summary_df.empty:
            return ""

        row = self.last_results.executive_summary_df.iloc[0]

        avg_wait = float(row.get("avg_wait_minutes_mean", 0))
        utilization = float(row.get("utilization_pct_mean", 0))
        avg_queue = float(row.get("avg_queue_length_mean", 0))

        if avg_wait > 60 or utilization >= 95 or avg_queue > 30:
            return (
                "\nALERTA DE SATURACIÓN:\n"
                "La configuración actual genera esperas altas, colas grandes o recursos casi al límite. "
                "Se recomienda aumentar capacidad, reducir demanda o revisar etapas críticas.\n"
            )

        return ""

    def _show_log(self) -> None:
        """Muestra una recomendación ejecutiva y la salida técnica.

        La idea es que el profesor vea primero la decisión operativa.
        La carpeta y los archivos quedan como respaldo técnico.
        """
        if self.last_results is None:
            return

        output_path = Path(self.output_dir)
      
        files_text = "\n".join(
            f"- {Path(path).name}"
            for path in self.last_results.paths.values()
        )

        saturation_text = self._build_saturation_message()

        self.log_box.setText(
            "RECOMENDACIÓN OPERATIVA\n"
            f"{self.last_results.recommendation}\n"
            f"{saturation_text}\n"
            "LECTURA EJECUTIVA\n"
            "El análisis compara alternativas de recursos para identificar una configuración "
            "que reduzca la espera sin sobredimensionar la capacidad del proceso.\n\n"
            "SALIDA TÉCNICA\n"
            f"Carpeta de resultados: {output_path}\n\n"
            "Archivos generados:\n"
            f"{files_text}"
        )

    def _show_wait_comparison_chart(self) -> None:
        """Muestra el gráfico de espera por servidores."""

        if self.last_results is None:
            self.chart_label.setText(
                "No existen resultados para mostrar."
            )
            return

        # El gráfico se busca directamente en la carpeta
        # correspondiente a la ejecución actual.
        chart_path = (
            Path(self.output_dir)
            / "comparacion_espera_servidores.png"
        )

        if not chart_path.exists():
            self.chart_label.setText(
                "No se pudo encontrar el gráfico generado.\n"
                f"Ruta buscada:\n{chart_path.resolve()}"
            )
            return

        pixmap = QPixmap(str(chart_path.resolve()))

        if pixmap.isNull():
            self.chart_label.setText(
                "El archivo existe, pero no se pudo cargar."
            )
            return

        scaled_pixmap = pixmap.scaled(
            self.chart_label.size(),
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation,
        )

        self.chart_label.setPixmap(scaled_pixmap)

    def open_output_folder(self) -> None:
        """Abre directamente la carpeta de resultados de la última ejecución.

        Antes solo se mostraba la ruta. Ahora se abre la carpeta exacta donde
        están el Excel, CSV y gráficos de la simulación actual.
        """

        output_path = Path(self.output_dir).resolve()
        output_path.mkdir(parents=True, exist_ok=True)

        QDesktopServices.openUrl(QUrl.fromLocalFile(str(output_path)))