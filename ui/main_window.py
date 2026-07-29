import cv2
from handlers.blender_handler import BlenderHandler
from handlers.editing_handler import EditingHandler
from handlers.tracking_handler import TrackingHandler
from handlers.video_handler import VideoHandler
from ui.graph_window import GraphWindow
from data.skeleton_manager import SkeletonManager
from ui.video_scene import VideoScene
from ui.video_view import VideoView

from utils.video_loader import VideoLoader
from data.points_manager import PointsManager

from PySide6.QtCore import Qt, QTimer

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QPushButton,
    QHBoxLayout,
    QVBoxLayout,
    QSlider,
    QListWidget,
    QListWidgetItem,
    QTextEdit, QTabWidget, QLabel, QLineEdit, QCheckBox, QInputDialog
)

from PySide6.QtGui import QPen, QColor, QFont, QPixmap, QImage


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.resize(1200, 800)

        # init data
        self.main_layout = QHBoxLayout()
        self.left_layout = QVBoxLayout()
        self.right_layout = QVBoxLayout()
        self.video_handler = VideoHandler(self)
        self.blender_handler = BlenderHandler(self)
        self.editing_handler = EditingHandler(self)
        self.tracking_handler = TrackingHandler(self)
        self.selected_point = None
        self.selected_connection = None
        self.selected_item_data = None
        self.tracks = None
        self.pixmap_item = None
        self.is_playing = False
        self.dragging_point = None
        self.total_frames_label = QLabel(
            "/ 1"
        )
        self.frame_edit = QLineEdit()

        self.frame_edit.setFixedWidth(
            80
        )

        self.loop_checkbox = QCheckBox(
            "Loop"
        )

        self.loop_checkbox.setChecked(
            True
        )

        self.smooth_button = QPushButton(
            "Smooth"
        )

        self.smooth_button.clicked.connect(
            self.tracking_handler.smooth_animation
        )


        self.dragging = False
        self.corrected_frames = {}
        self.timer = QTimer()
        self.right_panel = QVBoxLayout()
        self.point_was_moved = False
        self.total_frames = 0

        self.structure_list = QListWidget()
        self.log_widget = QTextEdit()
        self.log_widget.setReadOnly(True)
        self.properties_widget = QListWidget()
        self.toolbar_layout = QHBoxLayout()
        self.toolbar_layout_up = QHBoxLayout()

        self.tracking_errors = []
        self.current_error_index = -1
        self.fixed_errors = set()

        self.first_frame_button = QPushButton(
            "⏮"
        )
        self.last_frame_button = QPushButton(
            "⏭"
        )

        self.prev_frame_button = QPushButton(
            "⏪"
        )

        self.next_frame_button = QPushButton(
            "⏩"
        )

        self.prev_frame_button.clicked.connect(
            self.video_handler.previous_frame
        )

        self.first_frame_button.clicked.connect(
            self.video_handler.first_frame
        )

        self.last_frame_button.clicked.connect(
            self.video_handler.last_frame
        )

        self.frame_edit.returnPressed.connect(
            self.video_handler.goto_frame
        )
        self.next_frame_button.clicked.connect(
            self.video_handler.next_frame_show
        )

        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.tabs = QTabWidget()
        self.open_button = QPushButton("Open")
        self.play_button = QPushButton("▶")
        self.track_button = QPushButton("Run Tracking")
        self.visualize_button = QPushButton("Visualize Graph")
        self.blender_button = QPushButton("Export for Blender")
        self.delete_button = QPushButton(
            "❌ Delete Selected"
        )
        self.scene = VideoScene()
        self.view = VideoView(self.scene)
        self.selected_points = []
        self.point_items = []
        self.graph_window = GraphWindow()
        self.video_loader = VideoLoader()
        self.points_manager = PointsManager()
        self.skeleton_manager = SkeletonManager()

        self.create_widgets()
        self.create_layouts()
        self.connect_signals()
        self.init_state()

    def create_widgets(self):

        self.open_button.setToolTip(
            "Open video"
        )

        self.play_button.setToolTip(
            "Play / Pause"
        )

        self.track_button.setToolTip(
            "Track selected points"
        )

        self.visualize_button.setToolTip(
            "Show tracking graph"
        )

        self.blender_button.setToolTip(
            "Export Blender package"
        )

        self.delete_button.setToolTip(
            "Delete selected item"
        )

    def create_layouts(self):

        self.create_toolbar()

        self.create_toolbar_up()

        self.create_tabs()

        self.create_right_panel()

        self.create_main_layout()

    def create_toolbar_up(self):
        self.toolbar_layout_up.addWidget(
            self.open_button
        )

        self.toolbar_layout_up.addWidget(
            self.track_button
        )

        self.toolbar_layout_up.addWidget(
            self.smooth_button
        )

        self.toolbar_layout_up.addWidget(
            self.visualize_button
        )

        self.toolbar_layout_up.addWidget(
            self.blender_button
        )

    def create_toolbar(self):

        self.toolbar_layout.addWidget(
            self.first_frame_button
        )

        self.toolbar_layout.addWidget(
            self.prev_frame_button
        )

        self.toolbar_layout.addWidget(
            self.play_button
        )


        self.toolbar_layout.addWidget(
            self.next_frame_button
        )

        self.toolbar_layout.addWidget(
            self.last_frame_button
        )

        self.toolbar_layout.addWidget(
            self.frame_edit
        )

        self.toolbar_layout.addWidget(
            self.total_frames_label
        )

        self.toolbar_layout.addWidget(
            self.loop_checkbox
        )

    def create_tabs(self):

        logs_tab = QWidget()

        logs_layout = QVBoxLayout()

        logs_layout.addWidget(
            self.log_widget
        )

        logs_tab.setLayout(
            logs_layout
        )

        self.tabs.addTab(
            logs_tab,
            "Logs"
        )

    def create_right_panel(self):

        self.right_panel.addWidget(
            self.structure_list,
            stretch=3
        )

        self.right_panel.addWidget(
            self.delete_button
        )

        self.right_panel.addWidget(
            self.properties_widget,
            stretch=2
        )

    def create_main_layout(self):

        left_panel = QVBoxLayout()

        left_panel.addLayout(
            self.toolbar_layout_up
        )

        left_panel.addWidget(
            self.view,
            stretch=8
        )

        left_panel.addLayout(
            self.toolbar_layout
        )

        left_panel.addWidget(
            self.slider
        )

        left_panel.addWidget(
            self.tabs,
            stretch=3
        )

        main_layout = QHBoxLayout()

        main_layout.addLayout(
            left_panel,
            5
        )

        main_layout.addLayout(
            self.right_panel,
            1
        )

        container = QWidget()

        container.setLayout(
            main_layout
        )

        self.setCentralWidget(
            container
        )

    def connect_signals(self):

        self.scene.point_clicked.connect(
            self.editing_handler.add_point
        )

        self.open_button.clicked.connect(
            self.video_handler.open_video
        )

        self.play_button.clicked.connect(
            self.video_handler.toggle_play
        )

        self.track_button.clicked.connect(
            self.tracking_handler.run_tracking
        )

        self.structure_list.itemDoubleClicked.connect(
            self.rename_item
        )

        self.visualize_button.clicked.connect(
            self.tracking_handler.show_tracking_graph
        )

        self.blender_button.clicked.connect(
            self.blender_handler.generate_blender_package
        )

        self.structure_list.itemClicked.connect(
            self.structure_selected
        )

        self.delete_button.clicked.connect(
            self.delete_selected
        )

        self.slider.valueChanged.connect(
            self.video_handler.slider_changed
        )

        self.scene.mouse_moved.connect(
            self.drag_selected_point
        )

        self.scene.mouse_released.connect(
            self.stop_drag
        )

    def init_state(self):

        self.timer.timeout.connect(
            self.video_handler.next_frame
        )

        self.frame_edit.setText("1")

        self.track_button.setEnabled(False)

        self.visualize_button.setEnabled(False)

        self.blender_button.setEnabled(False)

        self.smooth_button.setEnabled(False)

        self.delete_button.setEnabled(False)


    def log(self, message):
        self.log_widget.append(
            f"[INFO] {message}"
        )

    def refresh_structure_panel(self):

        self.structure_list.clear()

        self.structure_list.addItem(
            "----- POINTS -----"
        )

        points = self.points_manager.get_points()

        for i in range(len(points)):
            name = (
                self.points_manager.get_point_name(i)
            )

            item = QListWidgetItem(
                f"P{i} - {name}"
            )

            item.setData(
                Qt.ItemDataRole.UserRole,
                ("point", i)
            )

            self.structure_list.addItem(
                item
            )

        self.structure_list.addItem(
            "----- CONNECTIONS -----"
        )

        connections = (
            self.skeleton_manager.get_connections()
        )

        self.track_button.setEnabled(
            len(connections) > 0
        )

        for idx, (p1, p2) in enumerate(
                connections
        ):
            name1 = (
                self.points_manager.get_point_name(
                    p1
                )
            )

            name2 = (
                self.points_manager.get_point_name(
                    p2
                )
            )

            item = QListWidgetItem(
                f"{name1} → {name2}"
            )

            item.setData(
                Qt.ItemDataRole.UserRole,
                ("connection", idx)
            )

            self.structure_list.addItem(
                item
            )

    def structure_selected(self, item):

        data = item.data(Qt.ItemDataRole.UserRole)

        if data is None:
            return

        self.selected_item_data = data
        self.selected_points.clear()

        self.selected_point = None
        self.selected_connection = None

        if data[0] == "point":
            self.selected_point = data[1]
            self.log(
                f"Point selected : P{data[1]}"
            )

        elif data[0] == "connection":
            self.selected_connection = data[1]
            p1, p2 = self.skeleton_manager.connections[
                self.selected_connection
            ]

            self.log(
                f"Connection selected : P{p1} -> P{p2}"
            )

        self.delete_button.setEnabled(True)

        frame = self.video_loader.get_current_frame()

        if frame is not None:
            self.display_frame(frame)

    def select_point(self, x, y):

        points = self.points_manager.get_points()

        for i, (px, py) in enumerate(points):

            color = Qt.GlobalColor.green

            if i == self.selected_point:
                color = Qt.GlobalColor.red
            QPen(color)

            dist = ((px - x) ** 2 + (py - y) ** 2) ** 0.5

            if dist < 15:

                self.selected_point = i
                self.selected_connection = None

                self.log(
                    f"Point selected : P{i}"
                )

                frame = self.video_loader.get_current_frame()

                if frame is not None:
                    self.display_frame(frame)

                return True

        return False

    def select_connection(self, x, y):
        print("SELECT CONNECTION CALLED")
        points = self.points_manager.get_points()

        for idx, (p1, p2) in enumerate(
                self.skeleton_manager.get_connections()
        ):

            x1, y1 = points[p1]
            x2, y2 = points[p2]

            mx = (x1 + x2) / 2
            my = (y1 + y2) / 2

            dist = ((mx - x) ** 2 + (my - y) ** 2) ** 0.5

            if dist < 20:

                self.selected_connection = idx
                self.selected_point = None

                self.log(
                    f"Connection selected : P{p1} -> P{p2}"
                )

                frame = self.video_loader.get_current_frame()

                if frame is not None:
                    self.display_frame(frame)

                return True

        return False

    def keyPressEvent(self, event):

        if event.key() == Qt.Key.Key_Delete:
            self.delete_selected()
            self.refresh_structure_panel()

    #   super().keyPfressEvent(event)

    def delete_selected(self):

        # ==========================
        # Delete from the view
        # ==========================

        if self.selected_connection is not None:

            if self.selected_connection < len(self.skeleton_manager.connections):
                p1, p2 = self.skeleton_manager.connections[self.selected_connection]

                self.log(f"Connection deleted : P{p1} -> P{p2}")
                del self.skeleton_manager.connections[self.selected_connection]

            self.selected_connection = None

        elif self.selected_point is not None:

            pid = self.selected_point

            if pid < len(self.points_manager.points):
                self.log(f"Point deleted : P{pid}")

                del self.points_manager.points[pid]

                new_connections = []

                for p1, p2 in self.skeleton_manager.connections:

                    if pid in (p1, p2):
                        continue

                    if p1 > pid:
                        p1 -= 1

                    if p2 > pid:
                        p2 -= 1

                    new_connections.append((p1, p2))

                self.skeleton_manager.connections = (
                    new_connections
                )

            self.selected_point = None

        # ==========================
        # Delete from the list
        # ==========================

        elif self.selected_item_data is not None:

            item_type, item_id = (
                self.selected_item_data
            )

            if item_type == "connection":

                if item_id < len(
                        self.skeleton_manager.connections
                ):
                    del self.skeleton_manager.connections[
                        item_id
                    ]

            elif item_type == "point" and item_id < len(self.points_manager.points):

                del self.points_manager.points[
                    item_id
                ]

                new_connections = []

                for p1, p2 in (
                        self.skeleton_manager.connections
                ):

                    if item_id in (p1, p2):
                        continue

                    if p1 > item_id:
                        p1 -= 1

                    if p2 > item_id:
                        p2 -= 1

                    new_connections.append(
                        (p1, p2)
                    )

                self.skeleton_manager.connections = (
                    new_connections
                )

        # ==========================
        # Reset sélection
        # ==========================

        self.selected_point = None
        self.selected_connection = None
        self.selected_item_data = None

        self.selected_points.clear()

        self.delete_button.setEnabled(
            False
        )

        # ==========================
        # Refresh UI
        # ==========================

        self.refresh_structure_panel()

        frame = self.video_loader.get_current_frame()

        if frame is not None:
            self.display_frame(frame)

    def clear_selection(self):
        self.selected_point = None
        self.selected_connection = None
        self.selected_item_data = None
        self.delete_button.setEnabled(False)

    def create_connection(self):
        p1 = self.selected_points[0]
        p2 = self.selected_points[1]

        if p1 != p2:
            exists = False
            for a, b in self.skeleton_manager.get_connections():
                if (a == p1 and b == p2) or (a == p2 and b == p1):
                    exists = True
                    break

            if not exists:
                self.skeleton_manager.add_connection(p1, p2)
                self.log(f"Connection created : P{p1} -> P{p2}")

                self.refresh_structure_panel()

        self.selected_points.clear()



    def select_tracked_point(
            self,
            x,
            y
    ):

        if self.tracks is None:
            return

        frame_id = (
                self.slider.value()
        )

        points = self.tracks[
            frame_id
        ]

        nearest = None

        min_dist = 20

        for i, (px, py) in enumerate(
                points
        ):

            dist = (
                    (
                            (px - x) ** 2
                            +
                            (py - y) ** 2
                    ) ** 0.5
            )

            if dist < min_dist:
                min_dist = dist

                nearest = i

        if nearest is None:
            return

        self.selected_point = nearest

        self.dragging_point = nearest

        self.dragging = True

        self.log(
            f"Tracked point selected : P{nearest}"
        )

        frame = (
            self.video_loader.get_current_frame()
        )

        if frame is not None:
            self.display_frame(
                frame
            )

    def drag_selected_point(
            self,
            x,
            y
    ):

        if not self.dragging:
            return

        if self.dragging_point is None:
            return

        frame_id = (
                self.slider.value()
        )

        self.tracks[
            frame_id
        ][
            self.dragging_point
        ] = [
            float(x),
            float(y)
        ]

        if frame_id not in self.corrected_frames:
            self.corrected_frames[
                frame_id
            ] = {}

        self.corrected_frames[
            frame_id
        ][
            self.dragging_point
        ] = (
            float(x),
            float(y)
        )

        frame = (
            self.video_loader.get_current_frame()
        )

        if frame is not None:
            self.display_frame(
                frame
            )

    def stop_drag(self):

        if not self.dragging:
            return

        if self.dragging_point is not None:
            self.log(
                f"Point corrected : P{self.dragging_point}"
            )

        self.dragging = False

        self.dragging_point = None

    def display_frame(self, frame):
        self.scene.clear()

    # =========================
    # Show image
    # =========================

        frame_rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        h, w, ch = frame_rgb.shape

        image = QImage(
            frame_rgb.data,
            w,
            h,
            ch * w,
            QImage.Format.Format_RGB888
        )

        pixmap = QPixmap.fromImage(
            image
        )

        self.pixmap_item = self.scene.addPixmap(
         pixmap
     )

        self.scene.setSceneRect(
            self.pixmap_item.boundingRect()
        )

    # ==================================
    # PRE TRACKING
    # ==================================

        if self.tracks is None:

            points = (
                self.points_manager.get_points()
            )

            self.draw_skeleton(
                points
            )

            for i, (x, y) in enumerate(points):

                radius = 10

                pen = QPen(
                    Qt.GlobalColor.red,
                    3
                )

                if i == self.selected_point:
                    pen = QPen(
                        Qt.GlobalColor.blue,
                        3
                    )

                self.scene.addEllipse(
                x - radius,
                y - radius,
                radius * 2,
                radius * 2,
                pen
                )

                name = ( self.points_manager.get_point_name(i))


                #name = f"P{i}"

                text = self.scene.addText(
                    f"{i}: {name}"
                )

                text.setFont(
                    QFont(
                        "Arial",
                        15
                    )
                )

                text.setDefaultTextColor(
                    QColor("yellow")
                )

                text.setPos(
                    x + 10,
                    y - 10
             )

            return

    # ==================================
    # POST TRACKING
    # ==================================

        current_frame_index = (
            self.slider.value()
        )

        if (
                current_frame_index < 0
                or
                current_frame_index >= len(
            self.tracks
        )
        ):
            return

        points = self.tracks[
            current_frame_index
        ]

    # -------------------------
    # Skeleton
    # -------------------------

        self.draw_skeleton(
            points
        )

    # -------------------------
    # Tracked Points
    # -------------------------

        for i, (x, y) in enumerate(points):

            radius = 8

            pen = QPen(
                Qt.GlobalColor.red,
                3
            )

            if i == self.selected_point:
                pen = QPen(
                    Qt.GlobalColor.blue,
                    3
                )

            item = self.scene.addEllipse(
                x - radius,
                y - radius,
                radius * 2,
                radius * 2,
                pen
            )

            item.setBrush(
                QColor(
                 0,
                    255,
                0
             )
            )

        # ---------------------
        # Point Name
        # ---------------------

            try:

                name = (
                    self.points_manager.get_point_name(
                        i
                    )
                )

            except Exception:

                name = f"P{i}"

            text = self.scene.addText(
                f"{i}: {name}"
            )

            text.setDefaultTextColor(
                QColor("yellow")
            )

            font = text.font()

            font.setPointSize(
                20
            )

            font.setBold(
                True
            )

            text.setFont(
                font
            )

            text.setPos(
                x + 8,
                y - 10
            )


    def draw_skeleton(self, points):
        for idx, (p1, p2) in enumerate(self.skeleton_manager.get_connections()):

            if p1 >= len(points) or p2 >= len(points):
                continue

            x1, y1 = points[p1]
            x2, y2 = points[p2]

            pen = QPen(QColor(0, 255, 255), 3)

            if idx == self.selected_connection:
                pen = QPen(
                    QColor(255, 0, 0),
                    5
                )

            line = self.scene.addLine(
                x1,
                y1,
                x2,
                y2,
                pen
            )

            line.setData(0, idx)

    def rename_item(
            self,
            item
    ):

        text, ok = (
            QInputDialog.getText(
                self,
                "Rename Point",
                "Name:"
            )
        )

        if not ok:
            return

        item_type, point_id = item.data(
            Qt.ItemDataRole.UserRole
        )

        self.points_manager.set_point_name(
            point_id,
            text
        )

        self.refresh_structure_panel()

