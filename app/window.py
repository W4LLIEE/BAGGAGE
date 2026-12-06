
from PySide6.QtWidgets import (
    QMainWindow,
    QTabWidget,
)

from core.airport import create_airport
from app.simulation_view import SimulationView
from app.analytics_view import AnalyticsView
from app.airport_builder import AirportBuilder

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("BAGGAGE | Airport Management System")
        self.resize(1400, 850)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        self.airport = create_airport()
        self.simulation_tab = SimulationView(self.airport)

        self.analytics_tab = AnalyticsView(
            self.simulation_tab.simulation
        )

        self.builder_tab = AirportBuilder()

        self.builder_tab.airport_ready.connect(
            self.load_built_airport
        )

        # Keep the main window and analytics synchronized
        # whenever a new airport is generated.
        self.simulation_tab.airport_changed.connect(
            self.on_airport_changed
        )

        self.tabs.addTab(self.simulation_tab, "Simulation")
        self.tabs.addTab(self.analytics_tab, "Analytics")
        self.tabs.addTab(self.builder_tab, "Airport Builder")

        self.tabs.currentChanged.connect(self.on_tab_changed)

    def load_built_airport(self, airport):
        self.airport = airport

        self.simulation_tab.load_airport(airport)

        self.analytics_tab.refresh(
            self.simulation_tab.simulation
        )

        self.tabs.setCurrentWidget(self.simulation_tab)

    def on_airport_changed(self, airport):
        self.airport = airport
        self.analytics_tab.refresh(
            self.simulation_tab.simulation
        )

    def on_tab_changed(self, index):
        if index == 1:
            self.analytics_tab.refresh(
                self.simulation_tab.simulation
            )
