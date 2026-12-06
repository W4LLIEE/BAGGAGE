from PySide6.QtWidgets import (
    QMainWindow,
    QTabWidget,
)
from core.airport import create_airport
from app.simulation_view import SimulationView
from app.analytics_view import AnalyticsView


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("BAGGAGE | Airport Management System")
        self.resize(1400, 850)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        self.airport = create_airport()
        self.simulation_tab = SimulationView(self.airport)

        # Always fetch the current simulation, including after a reset.
        self.analytics_tab = AnalyticsView(self.simulation_tab.simulation)

        self.tabs.addTab(self.simulation_tab, "Simulation")
        self.tabs.addTab(self.analytics_tab, "Analytics")

        self.tabs.currentChanged.connect(self.on_tab_changed)

    def on_tab_changed(self, index):
        if index == 1:
            self.analytics_tab.refresh(self.simulation_tab.simulation)