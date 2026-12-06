from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QFrame,
    QScrollArea,
    QProgressBar,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QSizePolicy,
)


class MetricCard(QFrame):
    def __init__(self, title, value="—", subtitle=""):
        super().__init__()
        self.setObjectName("metricCard")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 13, 16, 13)
        layout.setSpacing(5)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("metricTitle")

        self.value_label = QLabel(str(value))
        self.value_label.setObjectName("metricValue")

        self.subtitle_label = QLabel(subtitle)
        self.subtitle_label.setObjectName("metricSubtitle")
        self.subtitle_label.setWordWrap(True)

        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)
        layout.addWidget(self.subtitle_label)
        layout.addStretch()

    def set_value(self, value, subtitle=None):
        self.value_label.setText(str(value))
        if subtitle is not None:
            self.subtitle_label.setText(subtitle)


class AnalyticsView(QWidget):
    def __init__(self, simulation=None):
        super().__init__()
        self.simulation = simulation
        self._build_ui()
        self.refresh(simulation)

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 20, 24, 24)
        layout.setSpacing(18)

        header = QHBoxLayout()
        heading = QVBoxLayout()

        title = QLabel("Analytics Overview")
        title.setObjectName("pageTitle")

        description = QLabel(
            "Performance summary for the current airport simulation."
        )
        description.setObjectName("pageSubtitle")

        heading.addWidget(title)
        heading.addWidget(description)
        header.addLayout(heading)
        header.addStretch()

        self.run_status = QLabel("No simulation data")
        self.run_status.setObjectName("statusPill")
        header.addWidget(self.run_status, alignment=Qt.AlignmentFlag.AlignVCenter)
        layout.addLayout(header)

        # KPI cards
        self.cards = {
            "total": MetricCard("TOTAL BAGS"),
            "delivered": MetricCard("DELIVERED"),
            "delivery_rate": MetricCard("DELIVERY RATE"),
            "average_time": MetricCard("AVG. DELIVERY TIME"),
            "lost": MetricCard("LOST BAGS"),
            "simulation_time": MetricCard("SIMULATION TIME"),
        }

        cards_grid = QGridLayout()
        cards_grid.setHorizontalSpacing(12)
        cards_grid.setVerticalSpacing(12)

        for index, card in enumerate(self.cards.values()):
            cards_grid.addWidget(card, index // 3, index % 3)

        layout.addLayout(cards_grid)

        # Delivery outcomes
        middle = QGridLayout()
        middle.setHorizontalSpacing(14)
        middle.setVerticalSpacing(12)

        outcomes, outcomes_layout = self._panel("Delivery outcomes")

        self.outcome_summary = QLabel("No bags have been processed yet.")
        self.outcome_summary.setObjectName("sectionSubtitle")
        outcomes_layout.addWidget(self.outcome_summary)

        self.outcome_bar = QProgressBar()
        self.outcome_bar.setRange(0, 100)
        self.outcome_bar.setTextVisible(False)
        self.outcome_bar.setFixedHeight(12)
        outcomes_layout.addWidget(self.outcome_bar)

        self.outcome_legend = QLabel(
            "Delivered 0  •  Incomplete 0  •  Lost 0"
        )
        self.outcome_legend.setObjectName("sectionSubtitle")
        outcomes_layout.addWidget(self.outcome_legend)
        outcomes_layout.addStretch()

        # Average delivery time breakdown
        breakdown, breakdown_layout = self._panel("Average delivery time breakdown")


        self.breakdown_rows = {}

        for key, name in (
            ("station_wait", "Station waiting"),
            ("processing", "Station processing"),
            ("conveyor_wait", "Conveyor waiting"),
            ("transit", "Conveyor transit"),
        ):
            row = QVBoxLayout()
            top = QHBoxLayout()

            label = QLabel(name)
            value = QLabel("0")
            value.setObjectName("barValue")

            top.addWidget(label)
            top.addStretch()
            top.addWidget(value)

            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setTextVisible(False)
            bar.setFixedHeight(9)

            row.addLayout(top)
            row.addWidget(bar)
            breakdown_layout.addLayout(row)

            self.breakdown_rows[key] = (value, bar)

        middle.addWidget(outcomes, 0, 0)
        middle.addWidget(breakdown, 0, 1)
        middle.setColumnStretch(0, 1)
        middle.setColumnStretch(1, 1)

        layout.addLayout(middle)

        # Station performance
        station_panel, station_layout = self._panel("Station performance")

        # Average delivery time by priority
        priority_panel, priority_layout = self._panel(
            "Average delivery time by priority"
        )

        self.priority_rows = {}

        priorities = {
            1: "High",
            2: "Normal",
            3: "Low",
        }

        for priority, name in priorities.items():
            row = QHBoxLayout()

            label = QLabel(name)
            value = QLabel("—")
            value.setObjectName("barValue")

            row.addWidget(label)
            row.addStretch()
            row.addWidget(value)

            priority_layout.addLayout(row)
            self.priority_rows[priority] = value

        layout.addWidget(priority_panel)

        station_description = QLabel(
            "Workload and utilization across the airport's processing stations."
        )
        station_description.setObjectName("sectionSubtitle")
        station_layout.addWidget(station_description)

        self.station_table = QTableWidget(0, 6)
        self.station_table.setHorizontalHeaderLabels([
            "Station",
            "Type",
            "Bags served",
            "Utilization",
            "Peak queue",
            "Blocked ticks",
        ])

        self.station_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.station_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.station_table.verticalHeader().setVisible(False)
        self.station_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.station_table.setAlternatingRowColors(True)
        self.station_table.setMinimumHeight(320)

        station_layout.addWidget(self.station_table)
        layout.addWidget(station_panel)

        # Additional metrics
        footer = QGridLayout()

        self.minimum_card = MetricCard("FASTEST DELIVERY")
        self.maximum_card = MetricCard("SLOWEST DELIVERY")
        self.bottleneck_card = MetricCard("BUSIEST STATION")
        self.congestion_card = MetricCard("CONGESTION EVENTS")

        for index, card in enumerate((
            self.minimum_card,
            self.maximum_card,
            self.bottleneck_card,
            self.congestion_card,
        )):
            footer.addWidget(card, 0, index)

        layout.addLayout(footer)
        layout.addStretch()

        scroll.setWidget(page)
        root.addWidget(scroll)

        self.setStyleSheet("""
            QLabel#pageTitle {
                font-size: 25px;
                font-weight: 700;
            }
            QLabel#pageSubtitle, QLabel#sectionSubtitle {
                color: #8b929d;
                font-size: 12px;
            }
            QLabel#metricTitle {
                color: #9299a5;
                font-size: 10px;
                font-weight: 700;
            }
            QLabel#metricValue {
                font-size: 25px;
                font-weight: 700;
            }
            QLabel#metricSubtitle, QLabel#barValue {
                color: #9299a5;
                font-size: 11px;
            }
            QLabel#statusPill {
                background: #263b32;
                color: #8ed6aa;
                border-radius: 10px;
                padding: 6px 11px;
                font-weight: 600;
            }
            QFrame#metricCard, QFrame#analyticsPanel {
                background: palette(base);
                border: 1px solid palette(mid);
                border-radius: 9px;
            }
            QProgressBar {
                border: none;
                border-radius: 4px;
                background: palette(mid);
            }
            QProgressBar::chunk {
                border-radius: 4px;
                background: #3b9b79;
            }
            QTableWidget {
                border: 1px solid palette(mid);
                border-radius: 6px;
                gridline-color: palette(mid);
            }
            QHeaderView::section {
                padding: 8px 6px;
                border: none;
                border-bottom: 1px solid palette(mid);
                font-weight: 600;
            }
        """)

    @staticmethod
    def _panel(title):
        panel = QFrame()
        panel.setObjectName("analyticsPanel")
        panel.setFrameShape(QFrame.Shape.StyledPanel)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 14, 16, 16)
        layout.setSpacing(10)

        heading = QLabel(title)
        heading.setStyleSheet("font-size: 15px; font-weight: 650;")
        layout.addWidget(heading)

        return panel, layout

    def refresh(self, simulation=None):
        if simulation is not None:
            self.simulation = simulation

        simulation = self.simulation

        if simulation is None:
            return

        stats = simulation.get_statistics()

        total = stats["total_bags"]
        delivered = stats["delivered"]
        lost = stats["lost"]
        incomplete = stats["incomplete"]

        delivery_rate = delivered / total * 100 if total else 0

        self.run_status.setText(
            "Simulation completed" if simulation.is_finished()
            else "Simulation running" if simulation.time > 0
            else "Ready to run"
        )

        self.cards["total"].set_value(
            f"{total:,}", "Bags in this run"
        )
        self.cards["delivered"].set_value(
            f"{delivered:,}", f"{delivery_rate:.1f}% of all bags"
        )
        self.cards["delivery_rate"].set_value(
            f"{delivery_rate:.1f}%", "Successfully delivered"
        )
        self.cards["average_time"].set_value(
            f'{stats["average_delivery_time"]:,.2f}',
            "Ticks per delivered bag",
        )
        self.cards["lost"].set_value(
            f"{lost:,}", "Unable to reach destination"
        )
        self.cards["simulation_time"].set_value(
            f"{simulation.time:,}", "Elapsed simulation ticks"
        )

        self.outcome_summary.setText(
            f"{delivered:,} of {total:,} bags delivered"
        )
        self.outcome_bar.setValue(round(delivery_rate))
        self.outcome_legend.setText(
            f"Delivered {delivered:,}  •  "
            f"Incomplete {incomplete:,}  •  Lost {lost:,}"
        )

        breakdown_values = {
            "station_wait": stats["average_station_wait"],
            "processing": stats["average_processing_time"],
            "conveyor_wait": stats["average_conveyor_wait"],
            "transit": stats["average_transit_time"],
        }

        largest = max(breakdown_values.values(), default=0)

        for key, value in breakdown_values.items():
            label, bar = self.breakdown_rows[key]
            label.setText(f"{value:,.2f} ticks")
            bar.setValue(round(value / largest * 100) if largest else 0)

        # Average delivery time by priority
        priority_averages = stats["average_delivery_by_priority"]

        for priority, label in self.priority_rows.items():
            average = priority_averages.get(priority)

            label.setText(
                f"{average:,.2f} ticks"
                if average is not None
                else "No deliveries"
            )
            
        self.minimum_card.set_value(
            f'{stats["minimum_delivery_time"]:,.0f}', "Ticks"
        )
        self.maximum_card.set_value(
            f'{stats["maximum_delivery_time"]:,.0f}', "Ticks"
        )

        bottleneck = stats["bottleneck_station"] or "—"
        utilization = stats["bottleneck_utilization"] * 100

        self.bottleneck_card.set_value(
            bottleneck, f"{utilization:.1f}% station utilization"
        )
        self.congestion_card.set_value(
            f'{stats["congestion_waits"]:,}',
            f'{stats["reroutes"]:,} successful reroutes',
        )

        self._update_station_table(simulation)

    def _update_station_table(self, simulation):
        report = simulation.get_station_report()
        self.station_table.setRowCount(len(report))

        for row, (node_id, values) in enumerate(report.items()):
            node = simulation.airport.nodes[node_id]

            status = "" if node.available else " (offline)"

            entries = (
                f"{node.name} [{node_id}]{status}",
                node.kind.title(),
                f'{values["served"]:,}',
                f'{values["utilization"] * 100:.1f}%',
                f'{values["peak_queue"]:,}',
                f'{values["blocked_ticks"]:,}',
            )

            for column, value in enumerate(entries):
                item = QTableWidgetItem(value)

                if column >= 2:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                self.station_table.setItem(row, column, item)