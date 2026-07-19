"""Estilos visuales de la interfaz.

Versión clara ejecutiva:
- Mejor legibilidad en proyector.
- Apariencia más corporativa.
- Tablas más limpias para exposición.
"""

APP_STYLESHEET = """
QMainWindow {
    background-color: #F4F7FB;
}

QWidget {
    font-family: Segoe UI, Arial, sans-serif;
    font-size: 13px;
    color: #0F172A;
}

QLabel#titleLabel {
    font-size: 28px;
    font-weight: 900;
    color: #0F172A;
    padding: 12px;
}

QLabel#subtitleLabel {
    font-size: 13px;
    color: #475569;
    padding-bottom: 8px;
}

QGroupBox {
    border: 1px solid #CBD5E1;
    border-radius: 10px;
    margin-top: 12px;
    padding: 12px;
    background-color: #FFFFFF;
    font-weight: 700;
    color: #0F172A;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 14px;
    padding: 0 6px;
    color: #0F172A;
    background-color: #F4F7FB;
}

QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 6px;
}

QLineEdit:hover, QComboBox:hover, QSpinBox:hover, QDoubleSpinBox:hover, QTextEdit:hover {
    border: 1px solid #0F766E;
}

QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QTextEdit:focus {
    border: 2px solid #0F766E;
}

QComboBox::drop-down {
    border: none;
}

QPushButton {
    background-color: #0F766E;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    padding: 10px;
    font-weight: 800;
}

QPushButton:hover {
    background-color: #0D9488;
}

QPushButton:disabled {
    background-color: #CBD5E1;
    color: #64748B;
}

QTableWidget {
    background-color: #FFFFFF;
    alternate-background-color: #F1F5F9;
    color: #0F172A;
    gridline-color: #CBD5E1;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    selection-background-color: transparent;
    selection-color: #0F172A;
}

QTableWidget::item {
    padding: 4px;
}

QTableWidget::item:selected {
    background-color: transparent;
    color: #0F172A;
}

QTableWidget::item:focus {
    background-color: transparent;
    color: #0F172A;
}

QHeaderView::section {
    background-color: #E2E8F0;
    color: #0F172A;
    padding: 8px;
    border: 1px solid #CBD5E1;
    font-weight: 800;
}

QProgressBar {
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    text-align: center;
    background-color: #FFFFFF;
    color: #0F172A;
}

QProgressBar::chunk {
    background-color: #0F766E;
    border-radius: 8px;
}

QCheckBox {
    padding: 4px;
    color: #0F172A;
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
}

QTextEdit {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
}

QScrollBar:vertical {
    background: #F1F5F9;
    width: 10px;
    margin: 0px;
}

QScrollBar::handle:vertical {
    background: #94A3B8;
    min-height: 24px;
    border-radius: 5px;
}

QScrollBar::handle:vertical:hover {
    background: #64748B;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    background: #F1F5F9;
    height: 10px;
    margin: 0px;
}

QScrollBar::handle:horizontal {
    background: #94A3B8;
    min-width: 24px;
    border-radius: 5px;
}

QScrollBar::handle:horizontal:hover {
    background: #64748B;
}

QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal {
    width: 0px;
}
"""