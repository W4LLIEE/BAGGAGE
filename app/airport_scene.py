from PySide6.QtCore import Qt, Signal, QPointF
from PySide6.QtGui import (
    QColor,
    QBrush,
    QPen,
    QPainter,
    QPolygonF,
)
from PySide6.QtWidgets import (
    QGraphicsView,
    QGraphicsScene,
    QGraphicsEllipseItem,
    QGraphicsLineItem,
    QGraphicsPolygonItem,
    QGraphicsTextItem,
)
from PySide6.QtWidgets import QSizePolicy


class AirportNetworkView(QGraphicsView):
    item_selected = Signal(object)

    SCALE = 65
    NODE_RADIUS = 19

    NODE_COLOR = "#64748B"

    DESTINATION_PALETTE = [
        "#22D3EE",  # Cyan
        "#A78BFA",  # Purple
        "#FBBF24",  # Yellow
        "#34D399",  # Green
        "#FB7185",  # Pink
        "#60A5FA",  # Blue
        "#F97316",  # Orange
        "#A3E635",  # Lime
        "#E879F9",  # Magenta
        "#2DD4BF",  # Teal
    ]

    PRIORITY_COLORS = {
        1: "#EF4444",  # High
        2: "#FCA5A5",  # Medium
        3: "#FFFFFF",  # Low
    }

    def __init__(self, airport, parent=None):
        super().__init__(parent)

        self.airport = airport

        loading_stations = sorted(
            node_id
            for node_id, node in airport.nodes.items()
            if node.kind == "loading"
        )

        self.destination_colors = {
            node_id: self.DESTINATION_PALETTE[i % len(self.DESTINATION_PALETTE)]
            for i, node_id in enumerate(loading_stations)
        }

        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)

        self.node_items = {}
        self.conveyor_items = {}
        self.bag_items = []

        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setBackgroundBrush(QColor("#17212B"))
        self.setMinimumHeight(420)

        self.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        self.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        self.draw_network()
        self.scene.selectionChanged.connect(
            self.handle_selection
        )

        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        self.setMinimumHeight(550)
        self.setTransformationAnchor(
            QGraphicsView.ViewportAnchor.AnchorUnderMouse
        )
        self.setResizeAnchor(
            QGraphicsView.ViewportAnchor.AnchorViewCenter
        )

    def draw_network(self):
        self.scene.clear()
        self.node_items.clear()
        self.conveyor_items.clear()

        # Draw conveyors first so stations appear above them.
        for source, conveyors in self.airport.adjacency.items():
            for conveyor in conveyors:
                self.draw_conveyor(
                    source,
                    conveyor.destination,
                    conveyor,
                )

        # Draw stations.
        for node_id, node in self.airport.nodes.items():
            self.draw_node(node_id, node)

        self.draw_priority_legend()
        
        self.scene.setSceneRect(
            self.scene.itemsBoundingRect().adjusted(
                -60, -60, 60, 60
            )
        )

        self.fitInView(
            self.scene.sceneRect(),
            Qt.AspectRatioMode.KeepAspectRatio,
        )

    def get_position(self, node_id):
        node = self.airport.nodes[node_id]
        x, y = node.position

        return QPointF(
            x * self.SCALE + 60,
            y * self.SCALE + 60,
        )

    def draw_conveyor(self, source, destination, conveyor):
        start = self.get_position(source)
        end = self.get_position(destination)

        direction = end - start
        length = (direction.x() ** 2 + direction.y() ** 2) ** 0.5

        if length == 0:
            return

        unit_x = direction.x() / length
        unit_y = direction.y() / length

        radius = self.NODE_RADIUS + 3

        line_start = QPointF(
            start.x() + unit_x * radius,
            start.y() + unit_y * radius,
        )

        line_end = QPointF(
            end.x() - unit_x * radius,
            end.y() - unit_y * radius,
        )

        color = (
            QColor("#E74C3C")
            if not conveyor.available
            else QColor("#8395A7")
        )

        line = QGraphicsLineItem(
            line_start.x(),
            line_start.y(),
            line_end.x(),
            line_end.y(),
        )

        line.setPen(QPen(color, 4))
        line.setFlag(
            QGraphicsLineItem.GraphicsItemFlag.ItemIsSelectable
        )
        line.setData(
            0,
            ("conveyor", source, destination),
        )

        self.scene.addItem(line)

        # Draw a directional arrow.
        arrow_length = 12
        arrow_width = 7

        tip = line_end
        base = QPointF(
            tip.x() - unit_x * arrow_length,
            tip.y() - unit_y * arrow_length,
        )

        perpendicular_x = -unit_y
        perpendicular_y = unit_x

        arrow = QPolygonF([
            tip,
            QPointF(
                base.x() + perpendicular_x * arrow_width,
                base.y() + perpendicular_y * arrow_width,
            ),
            QPointF(
                base.x() - perpendicular_x * arrow_width,
                base.y() - perpendicular_y * arrow_width,
            ),
        ])

        arrow_item = QGraphicsPolygonItem(arrow)
        arrow_item.setBrush(QBrush(color))
        arrow_item.setPen(QPen(color))
        arrow_item.setAcceptedMouseButtons(
            Qt.MouseButton.NoButton
        )

        self.scene.addItem(arrow_item)

        self.conveyor_items[(source, destination)] = (
            line,
            arrow_item,
        )

    def update_conveyor_visual(self, source, destination):
        conveyor = self.airport.get_conveyor(source, destination)

        if conveyor is None:
            return

        color = (
            QColor("#E74C3C")
            if not conveyor.available
            else QColor("#8395A7")
        )

        items = self.conveyor_items.get((source, destination))

        if items is None:
            return

        line, arrow = items
        line.setPen(QPen(color, 4))
        arrow.setBrush(QBrush(color))
        arrow.setPen(QPen(color))

    def draw_node(self, node_id, node):
        position = self.get_position(node_id)

        if not node.available:
            color = "#E74C3C"
        elif node_id in self.destination_colors:
            color = self.destination_colors[node_id]
        else:
            color = self.NODE_COLOR

        circle = QGraphicsEllipseItem(
            position.x() - self.NODE_RADIUS,
            position.y() - self.NODE_RADIUS,
            self.NODE_RADIUS * 2,
            self.NODE_RADIUS * 2,
        )

        circle.setBrush(QBrush(QColor(color)))
        circle.setPen(QPen(QColor("#ECF0F1"), 2))

        circle.setFlag(
            QGraphicsEllipseItem.GraphicsItemFlag.ItemIsSelectable
        )
        circle.setData(0, ("node", node_id))

        self.scene.addItem(circle)
        self.node_items[node_id] = circle

        label = QGraphicsTextItem(node_id)
        label.setDefaultTextColor(QColor("#FFFFFF"))
        label.setPos(
            position.x() - 24,
            position.y() + self.NODE_RADIUS + 5,
        )
        label.setAcceptedMouseButtons(
            Qt.MouseButton.NoButton
        )

        self.scene.addItem(label)

    def update_node_visual(self, node_id):
        node = self.airport.nodes[node_id]
        circle = self.node_items.get(node_id)

        if circle is None:
            return

        if not node.available:
            color = "#E74C3C"
        elif node_id in self.destination_colors:
            color = self.destination_colors[node_id]
        else:
            color = self.NODE_COLOR

        circle.setBrush(QBrush(QColor(color)))

    def handle_selection(self):
        selected = self.scene.selectedItems()

        if not selected:
            return

        data = selected[0].data(0)

        if data:
            self.item_selected.emit(data)


    
    def update_simulation(self, simulation, fraction=0.0):
        # Remove old baggage markers.
        for item in self.bag_items:
            self.scene.removeItem(item)

        self.bag_items.clear()

        colors = {
            "WAITING": "#3498DB",
            "PROCESSING": "#2ECC71",
            "BLOCKED": "#E74C3C",
        }


        # Count bags at each station instead of drawing every bag.
        station_counts = {}

        for bag in simulation.bags:
            status = bag.status.name
            node_id = bag.current_node

            if node_id not in self.airport.nodes:
                continue

            if status in ("WAITING", "PROCESSING", "BLOCKED"):
                station_counts.setdefault(node_id, {
                    "WAITING": 0,
                    "PROCESSING": 0,
                    "BLOCKED": 0,
                })

                station_counts[node_id][status] += 1

        for node_id, counts in station_counts.items():
            center = self.get_position(node_id)

            waiting = counts["WAITING"]
            processing = counts["PROCESSING"]
            blocked = counts["BLOCKED"]

            if waiting + processing + blocked == 0:
                continue

            text = (
                f"W: {waiting}  P: {processing}  B: {blocked}"
            )

            label = self.scene.addText(text)
            label.setDefaultTextColor(QColor("#FFFFFF"))
            label.setFont(label.font())

            label.setPos(
                center.x() - 45,
                center.y() - 48,
            )

            label.setZValue(12)
            self.bag_items.append(label)


        # Draw bags travelling on conveyors.
        for arrival_time, bag, source, destination in simulation.in_transit:
            conveyor = self.airport.get_conveyor(
                source, destination
            )

            if conveyor is None:
                continue

            travel_time = max(1, conveyor.travel_time)
            departure_time = arrival_time - travel_time

            progress = (
                simulation.time + fraction - departure_time
            ) / travel_time

            progress = max(0.0, min(1.0, progress))

            start = self.get_position(source)
            end = self.get_position(destination)

            x = start.x() + (end.x() - start.x()) * progress
            y = start.y() + (end.y() - start.y()) * progress

            priority_color = self.PRIORITY_COLORS.get(
                bag.priority, "#FFFFFF"
            )

            destination_color = self.destination_colors.get(
                bag.destination, "#64748B"
            )

            marker = QGraphicsEllipseItem(
                x - 9, y - 9, 18, 18
            )

            marker.setBrush(
                QBrush(QColor(destination_color))
            )

            marker.setPen(
                QPen(QColor(priority_color), 4)
            )

            marker.setZValue(11)

            marker.setToolTip(
                f"Bag: {getattr(bag, 'bag_id', 'Unknown')}\n"
                f"Destination: {bag.destination}\n"
                f"Priority: {bag.priority}\n"
                f"Status: IN TRANSIT\n"
                f"Route: {source} → {destination}\n"
                f"Progress: {progress * 100:.0f}%"
            )

            self.scene.addItem(marker)
            self.bag_items.append(marker)


    def wheelEvent(self, event):
        if event.angleDelta().y() > 0:
            self.scale(1.15, 1.15)
        else:
            self.scale(1 / 1.15, 1 / 1.15)
    def reset_zoom(self):
        self.fitInView(
            self.scene.sceneRect(),
            Qt.AspectRatioMode.KeepAspectRatio,
        )

    def draw_priority_legend(self):
        x = 30
        y = 650

        title = self.scene.addText("BAGGAGE PRIORITY")
        title.setDefaultTextColor(QColor("#FFFFFF"))
        title.setPos(x, y)
        title.setZValue(20)

        entries = [
            ("Priority 1 - High", "#EF4444"),
            ("Priority 2 - Medium", "#FCA5A5"),
            ("Priority 3 - Low", "#FFFFFF"),
        ]

        for index, (name, color) in enumerate(entries):
            row_y = y + 35 + index * 30

            circle = self.scene.addEllipse(
                x,
                row_y,
                18,
                18,
                QPen(QColor(color), 4),
                QBrush(QColor("#64748B")),
            )

            circle.setZValue(20)

            label = self.scene.addText(name)
            label.setDefaultTextColor(QColor("#FFFFFF"))
            label.setPos(x + 30, row_y - 3)
            label.setZValue(20)
