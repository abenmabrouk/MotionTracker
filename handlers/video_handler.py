import cv2
from PySide6.QtWidgets import QMessageBox
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFileDialog

from handlers.editing_handler import EditingHandler


class VideoHandler:

    def __init__(self, main_window: "MainWindow"):
        self.main = main_window
        self.editing_handler = EditingHandler(self)


    def open_video(self):
        has_project = (
                len(self.main.points_manager.points) > 0
                or self.main.tracks is not None
        )

        if has_project:
            reply = QMessageBox.question(self.main,
                "Open New Video",
                (
                "Are you sure you want to open a new video?\n\n"
                "All points, connections, tracking data "
                "and manual corrections will be lost."
                ),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            # -----------------------------
            # Reset project
            # -----------------------------
            if reply != QMessageBox.StandardButton.Yes:
                return
        # -----------------------------
        # Open file dialog
        # -----------------------------
        self.reset_project()

        file_path, _ = QFileDialog.getOpenFileName(self.main,
            "Browse for video",
            "",
            "Videos (*.mp4 *.avi *.mov)"
        )

        if not file_path:
            return

        # -----------------------------
        # Load video
        # -----------------------------

        frame = self.main.video_loader.load_video(file_path)

        if frame is None:
            return

        # -----------------------------
        # Frame count
        # -----------------------------
        self.main.total_frames = int(
            self.main.video_loader.cap.get(
                cv2.CAP_PROP_FRAME_COUNT
            )
        )
        # -----------------------------
        # Slider
        # -----------------------------

        self.main.slider.blockSignals(True)
        self.main.slider.setMinimum(0)
        self.main.slider.setMaximum(self.main.total_frames - 1)

        self.main.slider.setValue(0)

        self.main.slider.blockSignals(False)

        # -----------------------------
        # Frame UI
        # -----------------------------

        self.main.frame_edit.setText("1")

        self.main.total_frames_label.setText(f"/ {self.main.total_frames}")

        # -----------------------------
        # Display first frame
        # -----------------------------

        self.main.display_frame(frame)

        self.main.view.fitInView(
            self.main.scene.sceneRect(),
            Qt.AspectRatioMode.KeepAspectRatio
        )

        self.main.log(
            f"Video loaded successfully ({self.main.total_frames} frames)"
        )


    def slider_changed(self, value):

        if self.main.video_loader.cap is None:
            return

        self.main.frame_edit.setText(str(value+1))

        self.main.video_loader.set_frame_position(value)

        frame = self.main.video_loader.read_next_frame()

        if frame is not None:
            self.main.display_frame(frame)

        if hasattr(self, "graph_window"):
            self.graph_window.update_current_frame(
                value
            )

    def next_frame(self):

        frame = (self.main.video_loader.read_next_frame() )
        if frame is None:
            if self.main.loop_checkbox.isChecked():
                self.main.video_loader.set_frame_position(0)
                self.main.slider.setValue(0)
                frame = (self.main.video_loader.read_next_frame())
                if frame is None:
                    return
            else:
                self.main.timer.stop()
                self.main.play_button.setText("▶")
                self.main.is_playing = False
                return
        self.main.display_frame(frame)
        current_frame = self.main.slider.value() + 1
        self.main.slider.blockSignals(True)
        self.main.slider.setValue(current_frame)
        self.main.slider.blockSignals(False)
        self.main.frame_edit.setText(str(current_frame))
        if hasattr(self, "graph_window"):
            self.graph_window.update_current_frame(
                current_frame
            )

    def next_frame_show(self):
        value = self.main.slider.value() + 1
        if value < self.main.total_frames:
            self.main.slider.setValue(value)

    def previous_frame(self):
        value = self.main.slider.value()
        if value >= 1:
            self.main.slider.setValue(value - 1)
        if hasattr(self, "graph_window"):
            self.graph_window.update_current_frame(
                value -1
            )



    def reset_project(self):

        # Points
        self.main.points_manager.points.clear()

        # Connections
        self.main.skeleton_manager.connections.clear()

        # Tracking
        self.main.tracks = None

        self.main.corrected_frames = {}

        self.main.tracking_errors = []

        self.main.fixed_errors = set()

        # UI
        self.main.selected_point = None

        self.main.selected_connection = None

        self.main.selected_points = []

        self.main.dragging = False

        self.main.dragging_point = None

        self.main.refresh_structure_panel()

        self.main.log_widget.clear()

        self.main.scene.clear()

        self.main.visualize_button.setEnabled(False)

        self.main.blender_button.setEnabled(False)


    def goto_frame(self):
        if self.main.video_loader.cap is None:
            return
        try:
            frame_id = int(self.main.frame_edit.text()) - 1
        except ValueError:
            return

        frame_id = max(0,
            min(
                frame_id,
                self.main.total_frames - 1
            )
        )
        self.main.slider.setValue(frame_id)
        self.main.frame_edit.setText(str(frame_id + 1))

    def toggle_play(self):

        if self.main.video_loader.cap is None:
            return

        if self.main.is_playing:
            self.main.timer.stop()

            self.main.play_button.setText(
                "▶"
            )
            self.main.is_playing = False

        else:
            fps = self.main.video_loader.get_fps()

            interval = int(
                1000 / fps
            )

            self.main.timer.start(
                interval
            )

            self.main.play_button.setText(
                "⏸"
            )

            self.main.is_playing = True

    def first_frame(self):
        self.main.slider.setValue(0)
    def last_frame(self):
        self.main.slider.setValue(self.main.total_frames-1)


