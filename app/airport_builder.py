
from PySide6.QtCore import Qt, Signal, QPointF
from PySide6.QtGui import QColor, QBrush, QPen
from PySide6.QtWidgets import (
    QWidget,
    QGraphicsView,
    QGraphicsScene,
    QGraphicsEllipseItem,
    QGraphicsLineItem,
    QGraphicsTextItem,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QGroupBox,
    QPushButton,
    QLabel,
    QComboBox,
    QLineEdit,
    QSpinBox,
    QMessageBox,
)

from core.graph import AirportGraph, Node


class BuilderCanvas(QGraphicsView):
    canvas_clicked = Signal(float, float)
    item_clicked = Signal(object)

    SCALE = 65
    RADIUS = 19

    def __init__(self):
        super().__init__()

        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)

        self.setBackgroundBrush(QColor("#17212B"))
        self.setMinimumHeight(550)

        self.setRenderHint(self.renderHints())

    def redraw(self, airport):
        self.scene.clear()

        # Draw conveyors first.
        for source, conveyors in airport.adjacency.items():
            for conveyor in conveyors:
                start = self.position(airport.nodes[source])
                end = self.position(
                    airport.nodes[conveyor.destination]
                )

                line = QGraphicsLineItem(
                    start.x(), start.y(),
                    end.x(), end.y(),
                )

                color = (
                    QColor("#E74C3C")
                    if not conveyor.available
                    else QColor("#8395A7")
                )

                line.setPen(QPen(color, 4))
                line.setData(
                    0,
                    ("conveyor", source, conveyor.destination),
                )

                self.scene.addItem(line)

        # Draw stations.
        for node_id, node in airport.nodes.items():
            center = self.position(node)

            colors = {
                "checkin": "#3498DB",
                "induction": "#9B59B6",
                "scanner": "#E67E22",
                "junction": "#64748B",
                "sorter": "#2ECC71",
                "loading": "#22D3EE",
            }

            circle = QGraphicsEllipseItem(
                center.x() - self.RADIUS,
                center.y() - self.RADIUS,
                self.RADIUS * 2,
                self.RADIUS * 2,
            )

            circle.setBrush(
                QBrush(QColor(colors.get(node.kind, "#64748B")))
            )
            circle.setPen(QPen(QColor("#FFFFFF"), 2))
            circle.setData(0, ("node", node_id))

            self.scene.addItem(circle)

            label = QGraphicsTextItem(node_id)
            label.setDefaultTextColor(QColor("#FFFFFF"))
            label.setPos(
                center.x() - 25,
                center.y() + self.RADIUS + 5,
            )
            label.setAcceptedMouseButtons(
                Qt.MouseButton.NoButton
            )

            self.scene.addItem(label)

        self.scene.setSceneRect(
            self.scene.itemsBoundingRect().adjusted(
                -100, -100, 100, 100
            )
        )

        self.fitInView(
            self.scene.sceneRect(),
            Qt.AspectRatioMode.KeepAspectRatio,
        )

    def position(self, node):
        x, y = node.position

        return QPointF(
            x * self.SCALE + 60,
            y * self.SCALE + 60,
        )

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            item = self.itemAt(event.position().toPoint())

            if item is not None:
                data = item.data(0)

                if data:
                    self.item_clicked.emit(data)
                    return

            point = self.mapToScene(event.position().toPoint())
            self.canvas_clicked.emit(point.x(), point.y())
            return

        super().mousePressEvent(event)


class AirportBuilder(QWidget):
    airport_ready = Signal(object)

    def __init__(self):
        super().__init__()

        self.airport = AirportGraph()
        self.mode = "select"
        self.selected = None
        self.connect_source = None

        self.build_ui()
        self.canvas.redraw(self.airport)

    def build_ui(self):
        root = QVBoxLayout(self)

        title = QLabel("Airport Builder")
        title.setStyleSheet(
            "font-size: 25px; font-weight: bold;"
        )

        description = QLabel(
            "Create your own baggage handling network."
        )

        root.addWidget(title)
        root.addWidget(description)

        content = QHBoxLayout()

        # Left-side controls.
        sidebar = QVBoxLayout()

        station_group = QGroupBox("Add station")
        station_layout = QVBoxLayout(station_group)

        self.kind_combo = QComboBox()
        self.kind_combo.addItems([
            "checkin",
            "induction",
            "scanner",
            "junction",
            "sorter",
            "loading",
        ])

        self.add_button = QPushButton("Add Station")
        self.add_button.clicked.connect(self.enable_add_mode)

        station_layout.addWidget(QLabel("Station type:"))
        station_layout.addWidget(self.kind_combo)
        station_layout.addWidget(self.add_button)

        sidebar.addWidget(station_group)

        connection_group = QGroupBox("Connections")
        connection_layout = QVBoxLayout(connection_group)

        self.connect_button = QPushButton("Connect Stations")
        self.connect_button.clicked.connect(
            self.enable_connect_mode
        )

        connection_layout.addWidget(self.connect_button)
        sidebar.addWidget(connection_group)

        edit_group = QGroupBox("Selected Item")
        edit_layout = QVBoxLayout(edit_group)
        form = QFormLayout()

        self.name_input = QLineEdit()

        self.processing_input = QSpinBox()
        self.processing_input.setRange(1, 10000)

        self.queue_input = QSpinBox()
        self.queue_input.setRange(1, 10000)

        self.travel_input = QSpinBox()
        self.travel_input.setRange(1, 10000)

        self.capacity_input = QSpinBox()
        self.capacity_input.setRange(1, 10000)

        form.addRow("Name:", self.name_input)
        form.addRow("Processing time:", self.processing_input)
        form.addRow("Queue capacity:", self.queue_input)
        form.addRow("Travel time:", self.travel_input)
        form.addRow("Conveyor capacity:", self.capacity_input)

        edit_layout.addLayout(form)

        self.apply_button = QPushButton("Apply Properties")
        self.apply_button.clicked.connect(self.apply_properties)

        self.delete_button = QPushButton("Delete Selected")
        self.delete_button.clicked.connect(self.delete_selected)

        edit_layout.addWidget(self.apply_button)
        edit_layout.addWidget(self.delete_button)

        sidebar.addWidget(edit_group)

        self.validate_button = QPushButton("Validate Airport")
        self.validate_button.clicked.connect(self.validate_airport)

        self.use_button = QPushButton("Use in Simulation")
        self.use_button.clicked.connect(self.use_airport)

        sidebar.addWidget(self.validate_button)
        sidebar.addWidget(self.use_button)

        self.status_label = QLabel("Ready.")
        self.status_label.setWordWrap(True)
        sidebar.addWidget(self.status_label)

        sidebar.addStretch()

        content.addLayout(sidebar, 1)

        # Main editing canvas.
        self.canvas = BuilderCanvas()
        self.canvas.canvas_clicked.connect(self.handle_canvas_click)
        self.canvas.item_clicked.connect(self.handle_item_click)

        content.addWidget(self.canvas, 4)

        root.addLayout(content)

        self.set_editor_enabled(False)

    def enable_add_mode(self):
        self.mode = "add"
        self.status_label.setText(
            "Click an empty area of the canvas to place a station."
        )

    def enable_connect_mode(self):
        self.mode = "connect"
        self.connect_source = None

        self.status_label.setText(
            "Click the source station, then the destination station."
        )

    def handle_canvas_click(self, x, y):
        if self.mode != "add":
            return

        kind = self.kind_combo.currentText()

        # Convert canvas coordinates into grid coordinates.
        grid_x = max(0, round((x - 60) / self.canvas.SCALE))
        grid_y = max(0, round((y - 60) / self.canvas.SCALE))

        # Avoid placing stations on top of each other.
        for node in self.airport.nodes.values():
            if node.position == (grid_x, grid_y):
                self.status_label.setText(
                    "There is already a station at that position."
                )
                return

        prefixes = {
            "checkin": "CI",
            "induction": "IND",
            "scanner": "SCR",
            "junction": "JCT",
            "sorter": "SORT",
            "loading": "LOAD",
        }

        prefix = prefixes[kind]
        index = 1

        while f"{prefix}-{index:02d}" in self.airport.nodes:
            index += 1

        node_id = f"{prefix}-{index:02d}"

        node = Node(
            node_id=node_id,
            name=f"{kind.title()} {index}",
            kind=kind,
            processing_time=1,
            position=(grid_x, grid_y),
            queue_capacity=100,
        )

        self.airport.add_node(node)
        self.canvas.redraw(self.airport)

        self.mode = "select"
        self.status_label.setText(
            f"Created {node_id}."
        )

    def handle_item_click(self, data):
        if self.mode == "connect" and data[0] == "node":
            self.handle_connect_click(data[1])
            return

        self.selected = data
        self.load_properties(data)

    def handle_connect_click(self, node_id):
        if self.connect_source is None:
            self.connect_source = node_id

            self.status_label.setText(
                f"Source: {node_id}. Now select a destination."
            )
            return

        source = self.connect_source
        destination = node_id

        self.connect_source = None
        self.mode = "select"

        if source == destination:
            self.status_label.setText(
                "A station cannot connect to itself."
            )
            return

        if self.airport.get_conveyor(source, destination):
            self.status_label.setText(
                "That conveyor already exists."
            )
            return

        self.airport.add_conveyor(
            source,
            destination,
            travel_time=2,
            capacity=8,
        )

        self.canvas.redraw(self.airport)

        self.status_label.setText(
            f"Created conveyor: {source} → {destination}"
        )

    def load_properties(self, data):
        if data[0] == "node":
            node = self.airport.nodes[data[1]]

            self.name_input.setText(node.name)
            self.processing_input.setValue(node.processing_time)
            self.queue_input.setValue(node.queue_capacity)

            self.travel_input.setValue(1)
            self.capacity_input.setValue(1)

            self.set_editor_enabled(True)

        elif data[0] == "conveyor":
            conveyor = self.airport.get_conveyor(data[1], data[2])

            self.name_input.setText(
                f"{data[1]} → {data[2]}"
            )
            self.travel_input.setValue(conveyor.travel_time)
            self.capacity_input.setValue(conveyor.capacity)

            self.processing_input.setValue(1)
            self.queue_input.setValue(1)

            self.set_editor_enabled(True)

    def apply_properties(self):
        if self.selected is None:
            return

        if self.selected[0] == "node":
            node = self.airport.nodes[self.selected[1]]

            node.name = self.name_input.text().strip() or node.name
            node.processing_time = self.processing_input.value()
            node.queue_capacity = self.queue_input.value()

        elif self.selected[0] == "conveyor":
            conveyor = self.airport.get_conveyor(
                self.selected[1],
                self.selected[2],
            )

            conveyor.travel_time = self.travel_input.value()
            conveyor.capacity = self.capacity_input.value()

        self.canvas.redraw(self.airport)
        self.status_label.setText("Properties updated.")

    def delete_selected(self):
        if self.selected is None:
            return

        if self.selected[0] == "node":
            node_id = self.selected[1]

            del self.airport.nodes[node_id]
            del self.airport.adjacency[node_id]

            # Remove all incoming connections too.
            for source in self.airport.adjacency:
                self.airport.adjacency[source] = [
                    edge
                    for edge in self.airport.adjacency[source]
                    if edge.destination != node_id
                ]

        elif self.selected[0] == "conveyor":
            source, destination = self.selected[1:]

            self.airport.adjacency[source] = [
                edge
                for edge in self.airport.adjacency[source]
                if edge.destination != destination
            ]

        self.selected = None
        self.set_editor_enabled(False)
        self.canvas.redraw(self.airport)

        self.status_label.setText("Selected item deleted.")

    def set_editor_enabled(self, enabled):
        for widget in (
            self.name_input,
            self.processing_input,
            self.queue_input,
            self.travel_input,
            self.capacity_input,
            self.apply_button,
            self.delete_button,
        ):
            widget.setEnabled(enabled)

    def validate_airport(self):
        errors = []

        checkins = {
            node_id
            for node_id, node in self.airport.nodes.items()
            if node.kind == "checkin"
        }

        loading = {
            node_id
            for node_id, node in self.airport.nodes.items()
            if node.kind == "loading"
        }

        if not checkins:
            errors.append("Add at least one check-in station.")

        if not loading:
            errors.append("Add at least one loading station.")

        for node_id, node in self.airport.nodes.items():
            if node.processing_time < 1:
                errors.append(
                    f"{node_id} has an invalid processing time."
                )

        # Every check-in must be able to reach every loading station.
        for start in checkins:
            visited = set()
            stack = [start]

            while stack:
                current = stack.pop()

                if current in visited:
                    continue

                visited.add(current)

                for edge in self.airport.get_neighbors(current):
                    if edge.available:
                        stack.append(edge.destination)

            unreachable = loading - visited

            if unreachable:
                errors.append(
                    f"{start} cannot reach: "
                    + ", ".join(sorted(unreachable))
                )

        if errors:
            self.status_label.setText(
                "Validation failed:\n" + "\n".join(errors)
            )
            return False

        self.status_label.setText(
            f"Valid airport: {self.airport.node_count()} stations, "
            f"{self.airport.conveyor_count()} conveyors."
        )

        return True

    def use_airport(self):
        if not self.validate_airport():
            QMessageBox.warning(
                self,
                "Invalid Airport",
                "Fix the validation errors before using this airport."
            )
            return

        self.airport_ready.emit(self.airport)
