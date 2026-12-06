from PySide6.QtCore import QTimer, QElapsedTimer, Signal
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
from core.map_generator import generate_random_airport



class SimulationView(QWidget):

    airport_changed = Signal(object)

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
        self.main_layout = main_layout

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

        self.map_seed = QSpinBox()
        self.map_seed.setRange(-1, 999999)
        self.map_seed.setValue(-1)
        self.map_seed.setToolTip(
            "-1 generates a random map. Any other number reproduces a specific map."
        )

        config_layout.addWidget(QLabel("Map seed:"))
        config_layout.addWidget(self.map_seed)
        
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

        self.generate_map_button = QPushButton("Generate Random Map")
        self.generate_map_button.clicked.connect(self.generate_random_map)

        controls.addWidget(self.generate_map_button)

        # Interactive airport network
        self.network_view = AirportNetworkView(self.airport)
        self.network_view.item_selected.connect(self.show_item_details)

        main_layout.addWidget(self.network_view, stretch=5)

        # Conveyor controls
        self.selected_conveyor = None
        self.selected_node = None

        conveyor_group = QGroupBox("Conveyor Controls")
        conveyor_layout = QGridLayout(conveyor_group)

        self.details_label = QLabel(
            "Select a station or conveyor to inspect it."
        )
        conveyor_layout.addWidget(self.details_label, 0, 0, 1, 4)

        self.conveyor_status_button = QPushButton("Take Offline")
        self.conveyor_status_button.clicked.connect(
            self.toggle_conveyor_status
        )

        self.capacity_input = QSpinBox()
        self.capacity_input.setRange(1, 1000)

        self.travel_time_input = QSpinBox()
        self.travel_time_input.setRange(1, 10000)

        self.apply_conveyor_button = QPushButton("Apply Changes")
        self.apply_conveyor_button.clicked.connect(
            self.apply_conveyor_changes
        )

        conveyor_layout.addWidget(QLabel("Capacity:"), 1, 0)
        conveyor_layout.addWidget(self.capacity_input, 1, 1)
        conveyor_layout.addWidget(QLabel("Travel time:"), 1, 2)
        conveyor_layout.addWidget(self.travel_time_input, 1, 3)

        conveyor_layout.addWidget(self.conveyor_status_button, 2, 0, 1, 2)
        conveyor_layout.addWidget(self.apply_conveyor_button, 2, 2, 1, 2)

        main_layout.addWidget(conveyor_group)

        self.set_conveyor_controls_enabled(False)

        # Node controls
        node_group = QGroupBox("Node Controls")
        node_layout = QGridLayout(node_group)

        self.node_details_label = QLabel("Select a station to inspect it.")
        node_layout.addWidget(self.node_details_label, 0, 0, 1, 4)

        self.node_status_button = QPushButton("Take Offline")
        self.node_status_button.clicked.connect(self.toggle_node_status)

        self.processing_time_input = QSpinBox()
        self.processing_time_input.setRange(1, 10000)

        self.queue_capacity_input = QSpinBox()
        self.queue_capacity_input.setRange(1, 10000)

        self.apply_node_button = QPushButton("Apply Changes")
        self.apply_node_button.clicked.connect(self.apply_node_changes)

        node_layout.addWidget(QLabel("Processing time:"), 1, 0)
        node_layout.addWidget(self.processing_time_input, 1, 1)
        node_layout.addWidget(QLabel("Queue capacity:"), 1, 2)
        node_layout.addWidget(self.queue_capacity_input, 1, 3)

        node_layout.addWidget(self.node_status_button, 2, 0, 1, 2)
        node_layout.addWidget(self.apply_node_button, 2, 2, 1, 2)

        main_layout.addWidget(node_group)

        self.set_node_controls_enabled(False)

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

        if self.selected_conveyor is not None:
            self.show_item_details(
                ("conveyor", *self.selected_conveyor)
            )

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
        self.selected_conveyor = None
        self.selected_node = None

        editable = (
            self.simulation.time == 0
            and not self.timer.isActive()
        )

        if data[0] == "node":
            node_id = data[1]
            node = self.airport.nodes[node_id]

            self.selected_node = node_id

            status = "ONLINE" if node.available else "OFFLINE"

            self.node_details_label.setText(
                f"STATION: {node_id} | "
                f"Type: {node.kind} | "
                f"Status: {status}"
            )

            self.processing_time_input.setValue(node.processing_time)
            self.queue_capacity_input.setValue(node.queue_capacity)

            self.node_status_button.setText(
                "Take Offline" if node.available else "Bring Online"
            )

            self.set_node_controls_enabled(editable)
            self.set_conveyor_controls_enabled(False)

        elif data[0] == "conveyor":
            source, destination = data[1], data[2]
            conveyor = self.airport.get_conveyor(source, destination)

            self.selected_conveyor = (source, destination)

            status = "ONLINE" if conveyor.available else "OFFLINE"

            self.details_label.setText(
                f"CONVEYOR: {source} → {destination} | "
                f"Status: {status}"
            )

            self.capacity_input.setValue(conveyor.capacity)
            self.travel_time_input.setValue(conveyor.travel_time)

            self.conveyor_status_button.setText(
                "Take Offline" if conveyor.available else "Bring Online"
            )

            self.set_conveyor_controls_enabled(editable)
            self.set_node_controls_enabled(False)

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

    def set_conveyor_controls_enabled(self, enabled):
        self.conveyor_status_button.setEnabled(enabled)
        self.capacity_input.setEnabled(enabled)
        self.travel_time_input.setEnabled(enabled)
        self.apply_conveyor_button.setEnabled(enabled)

    def toggle_conveyor_status(self):
        if self.selected_conveyor is None:
            return

        if self.simulation.time != 0 or self.timer.isActive():
            return

        source, destination = self.selected_conveyor
        conveyor = self.airport.get_conveyor(source, destination)

        self.airport.set_conveyor_status(
            source,
            destination,
            not conveyor.available,
        )

        self.network_view.update_conveyor_visual(source, destination)
        self.show_item_details(
            ("conveyor", source, destination)
        )

    def apply_conveyor_changes(self):
        if self.selected_conveyor is None:
            return

        if self.simulation.time != 0 or self.timer.isActive():
            return

        source, destination = self.selected_conveyor
        conveyor = self.airport.get_conveyor(source, destination)

        conveyor.capacity = self.capacity_input.value()
        conveyor.travel_time = self.travel_time_input.value()

        self.show_item_details(
            ("conveyor", source, destination)
        )

    def set_node_controls_enabled(self, enabled):
        self.node_status_button.setEnabled(enabled)
        self.processing_time_input.setEnabled(enabled)
        self.queue_capacity_input.setEnabled(enabled)
        self.apply_node_button.setEnabled(enabled)


    def toggle_node_status(self):
        if self.selected_node is None:
            return

        if self.simulation.time != 0 or self.timer.isActive():
            return

        node = self.airport.nodes[self.selected_node]

        self.airport.set_node_status(
            self.selected_node,
            not node.available,
        )
        self.network_view.update_node_visual(self.selected_node)

        self.show_item_details(("node", self.selected_node))
        


    def apply_node_changes(self):
        if self.selected_node is None:
            return

        if self.simulation.time != 0 or self.timer.isActive():
            return

        node = self.airport.nodes[self.selected_node]

        node.processing_time = self.processing_time_input.value()
        node.queue_capacity = self.queue_capacity_input.value()

        self.show_item_details(("node", self.selected_node))

    def generate_random_map(self):
        self.pause()

        seed = self.map_seed.value()

        airport = generate_random_airport(
            seed=None if seed == -1 else seed
        )

        self.load_airport(airport)

        self.status_label.setText(
            f"Status: Random map generated "
            f"({self.airport.node_count()} stations, "
            f"{self.airport.conveyor_count()} conveyors)"
        )
        
    def load_airport(self, airport):
        self.pause()

        self.airport = airport

        old_view = self.network_view

        self.network_view = AirportNetworkView(self.airport)
        self.network_view.item_selected.connect(
            self.show_item_details
        )

        self.main_layout.replaceWidget(
            old_view,
            self.network_view,
        )

        old_view.deleteLater()

        self.selected_node = None
        self.selected_conveyor = None

        self.set_node_controls_enabled(False)
        self.set_conveyor_controls_enabled(False)

        self.node_details_label.setText(
            "Select a station to inspect it."
        )
        self.details_label.setText(
            "Select a station or conveyor to inspect it."
        )

        self.reset_simulation()

        self.network_view.update_simulation(self.simulation)
        self.network_view.reset_zoom()

        self.airport_changed.emit(self.airport)