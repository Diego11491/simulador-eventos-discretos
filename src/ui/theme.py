"""Estilos visuales de la interfaz.

Separar el diseño visual en este archivo ayuda a que main_window.py no quede
mezclado con colores y estilos. Esto es buena práctica para exposición.
"""

APP_STYLESHEET = """
QMainWindow {
    background-color: #101820;
}

QWidget {
    font-family: Segoe UI;
    font-size: 13px;
    color: #F5F5F5;
}

QLabel#titleLabel {
    font-size: 26px;
    font-weight: 800;
    color: #FFFFFF;
    padding: 12px;
}

QLabel#subtitleLabel {
    font-size: 13px;
    color: #D5DCE3;
    padding-bottom: 8px;
}

QGroupBox {
    border: 1px solid #3D4A57;
    border-radius: 10px;
    margin-top: 12px;
    padding: 12px;
    background-color: #18232E;
    font-weight: 600;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 14px;
    padding: 0 6px;
    color: #FFFFFF;
}

QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit {
    background-color: #222E3A;
    color: #FFFFFF;
    border: 1px solid #4B5B6B;
    border-radius: 6px;
    padding: 6px;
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
    font-weight: 700;
}

QPushButton:hover {
    background-color: #0D9488;
}

QPushButton:disabled {
    background-color: #45515F;
    color: #B8C0C8;
}

QTableWidget {
    background-color: #18232E;
    alternate-background-color: #22303D;
    color: #FFFFFF;
    gridline-color: #3D4A57;
    border: 1px solid #3D4A57;
    border-radius: 8px;
    selection-background-color: transparent;
    selection-color: #FFFFFF;
}

QHeaderView::section {
    background-color: #263442;
    color: #FFFFFF;
    padding: 8px;
    border: 1px solid #3D4A57;
    font-weight: 700;
}

QProgressBar {
    border: 1px solid #4B5B6B;
    border-radius: 8px;
    text-align: center;
    background-color: #222E3A;
    color: #FFFFFF;
}

QProgressBar::chunk {
    background-color: #0D9488;
    border-radius: 8px;
}

QCheckBox {
    padding: 4px;
}

QTableWidget::item:selected {
    background-color: transparent;
    color: #FFFFFF;
}

QTableWidget::item:focus {
    background-color: transparent;
    color: #FFFFFF;
}
"""