from PySide6.QtCore import QTimer, QElapsedTimer
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QComboBox,
    QGroupBox,
)

from core.simulation import BaggageSimulation
from core.generator import generate_bags
from core.baggage import BaggageStatus
from app.airport_scene import AirportNetworkView



class SimulationView(QWidget):
    def __init__(self, airport):
        super().__init__()

        self.airport = airport
        self.simulation = None

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.advance)

        self.animation_clock = QElapsedTimer()

        self.animation_timer = QTimer(self)
        self.animation_timer.timeout.connect(self.refresh_animation)
        self.animation_timer.setInterval(33)

        self.build_ui()
        self.reset_simulation()

    def build_ui(self):
        main_layout = QVBoxLayout(self)

        # Header
        title = QLabel("Airport Simulation")
        title.setStyleSheet("font-size: 26px; font-weight: bold;")
        main_layout.addWidget(title)

        # Configuration
        config = QGroupBox("Simulation Configuration")
        config_layout = QHBoxLayout(config)

        self.bag_count = QSpinBox()
        self.bag_count.setRange(1, 10000)
        self.bag_count.setValue(1000)

        self.arrival_rate = QSpinBox()
        self.arrival_rate.setRange(1, 20)
        self.arrival_rate.setValue(5)

        self.speed = QComboBox()
        self.speed.addItems(["0.05x", "0.1x", "0.25x", "0.5x", "1x", "2x", "4x"])
        self.speed.setCurrentText("1x")
        self.speed.currentTextChanged.connect(self.update_speed)

        config_layout.addWidget(QLabel("Total bags:"))
        config_layout.addWidget(self.bag_count)

        config_layout.addWidget(QLabel("Bags per tick:"))
        config_layout.addWidget(self.arrival_rate)

        config_layout.addWidget(QLabel("Speed:"))
        config_layout.addWidget(self.speed)

        main_layout.addWidget(config)

        # Controls
        controls = QHBoxLayout()

        self.start_button = QPushButton("Start")
        self.pause_button = QPushButton("Pause")
        self.reset_button = QPushButton("Reset")

        self.start_button.clicked.connect(self.start)
        self.pause_button.clicked.connect(self.pause)
        self.reset_button.clicked.connect(self.reset_simulation)

        controls.addWidget(self.start_button)
        controls.addWidget(self.pause_button)
        controls.addWidget(self.reset_button)

        main_layout.addLayout(controls)

        # Interactive airport network
        self.network_view = AirportNetworkView(self.airport)
        self.network_view.item_selected.connect(self.show_item_details)

        main_layout.addWidget(self.network_view, stretch=5)

        # Details for the selected station or conveyor
        self.details_label = QLabel(
            "Select a station or conveyor to inspect it."
        )
        self.details_label.setStyleSheet(
            "font-size: 14px; padding: 8px; "
            "background-color: #263442; border-radius: 5px;"
        )
        main_layout.addWidget(self.details_label)

        # Live statistics
        stats_group = QGroupBox("Live Statistics")
        stats_layout = QGridLayout(stats_group)

        self.stat_labels = {}

        stats = [
            ("total", "Total bags"),
            ("delivered", "Delivered"),
            ("waiting", "Waiting"),
            ("processing", "Processing"),
            ("transit", "In transit"),
            ("blocked", "Blocked"),
            ("lost", "Lost"),
        ]

        for index, (key, name) in enumerate(stats):
            label = QLabel("0")
            label.setStyleSheet(
                "font-size: 24px; font-weight: bold;"
            )

            name_label = QLabel(name)

            stats_layout.addWidget(name_label, 0, index)
            stats_layout.addWidget(label, 1, index)

            self.stat_labels[key] = label

        main_layout.addWidget(stats_group)

        # Simulation status
        self.time_label = QLabel("Simulation time: 0")
        self.status_label = QLabel("Status: Ready")

        main_layout.addWidget(self.time_label)
        main_layout.addWidget(self.status_label)

        main_layout.addStretch()

    def reset_simulation(self):
        self.timer.stop()

        self.simulation = BaggageSimulation(self.airport)

        bags = generate_bags(
            self.bag_count.value(),
            self.airport,
            seed=42,
        )

        rate = self.arrival_rate.value()

        for index, (bag, start_node) in enumerate(bags):
            release_time = index // rate
            self.simulation.add_bag(
                bag,
                start_node,
                release_time=release_time,
            )

        self.status_label.setText("Status: Ready")
        self.update_statistics()

    def start(self):
        if self.simulation.is_finished():
            return

        self.update_speed()
        self.timer.start()
        self.animation_clock.start()
        self.animation_timer.start()
        self.status_label.setText("Status: Running")

    def pause(self):
        self.timer.stop()
        self.animation_timer.stop()
        self.status_label.setText("Status: Paused")

    def update_speed(self, *_):
        intervals = {
            "0.05x": 2000,
            "0.1x": 1000,
            "0.25x": 400,
            "0.5x": 200,
            "1x": 100,
            "2x": 50,
            "4x": 25,
        }

        self.timer.setInterval(
            intervals[self.speed.currentText()]
        )

    def advance(self):
        self.simulation.step()
        self.animation_clock.restart()
        self.refresh_animation()
        self.update_statistics()

        if self.simulation.is_finished():
            self.timer.stop()
            self.status_label.setText("Status: Completed")

    def update_statistics(self):
        bags = self.simulation.bags

        counts = {
            status: sum(1 for bag in bags if bag.status == status)
            for status in BaggageStatus
        }

        values = {
            "total": len(bags),
            "delivered": counts[BaggageStatus.DELIVERED],
            "waiting": counts[BaggageStatus.WAITING],
            "processing": counts[BaggageStatus.PROCESSING],
            "transit": counts[BaggageStatus.IN_TRANSIT],
            "blocked": counts[BaggageStatus.BLOCKED],
            "lost": counts[BaggageStatus.LOST],
        }

        for key, value in values.items():
            self.stat_labels[key].setText(str(value))

        self.time_label.setText(
            f"Simulation time: {self.simulation.time}"
        )

    def show_item_details(self, data):
        if data[0] == "node":
            node_id = data[1]
            node = self.airport.nodes[node_id]
            self.details_label.setText(
                f"STATION: {node_id} | "
                f"Type: {node.kind} | "
                f"Processing time: {node.processing_time}"
            )
        elif data[0] == "conveyor":
            source, destination = data[1], data[2]
            conveyor = self.airport.get_conveyor(source, destination)
            status = "ONLINE" if conveyor.available else "OFFLINE"
            self.details_label.setText(
                f"CONVEYOR: {source} → {destination} | "
                f"Travel time: {conveyor.travel_time} | "
                f"Capacity: {conveyor.capacity} | "
                f"Status: {status}"
            )

    def refresh_animation(self):
        if self.simulation is None:
            return

        interval = max(1, self.timer.interval())

        fraction = min(
            self.animation_clock.elapsed() / interval,
            1.0,
        )

        self.network_view.update_simulation(
            self.simulation,
            fraction,
        )