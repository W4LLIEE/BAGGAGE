from PySide6.QtWidgets import (
    QMainWindow,
    QTabWidget,
    QWidget,
    QVBoxLayout,
    QLabel,
)
from core.airport import create_airport
from app.simulation_view import SimulationView


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("BAGGAGE | Airport Management System")
        self.resize(1400, 850)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        self.airport = create_airport()
        self.simulation_tab = SimulationView(self.airport)
        self.analytics_tab = self.create_placeholder("Live Analytics")

        self.tabs.addTab(self.simulation_tab, "Simulation")
        self.tabs.addTab(self.analytics_tab, "Analytics")

    def create_placeholder(self, title):
        page = QWidget()
        layout = QVBoxLayout(page)

        label = QLabel(title)
        label.setStyleSheet("font-size: 24px; font-weight: bold;")

        layout.addWidget(label)
        layout.addStretch()

        return page
