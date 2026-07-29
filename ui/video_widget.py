import cv2

from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import QLabel
from PySide6.QtCore import Qt, Signal


class VideoWidget(QLabel):

    point_clicked = Signal(int, int)
    point_removed = Signal()

    def __init__(self):
        super().__init__()
        self.setScaledContents(False)

        self.current_pixmap = None
        self.current_frame = None
        self.original_frame = None

        self.setAlignment(Qt.AlignCenter)
        self.setText("No video loaded")

    def set_frame(self, frame):

        self.current_frame = frame.copy()

        if self.original_frame is None:
            self.original_frame = frame.copy()

        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        h, w, ch = frame_rgb.shape

        bytes_per_line = ch * w

        image = QImage(
            frame_rgb.data,
            w,
            h,
            bytes_per_line,
            QImage.Format_RGB888
        )

        pixmap = QPixmap.fromImage(image)

        self.current_pixmap = pixmap
        self.resize(w, h)
        self.setPixmap(pixmap)

    def draw_points(self, points):

        if self.original_frame is None:
            return

        frame = self.original_frame.copy()

        for idx, (x, y) in enumerate(points):

            cv2.circle(
                frame,
                (x, y),
                6,
                (0, 0, 255),
                -1
            )

            cv2.putText(
                frame,
                str(idx),
                (x + 10, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

        self.set_frame(frame)

    def mousePressEvent(self, event):

        if self.current_pixmap is None:
            return

        if self.original_frame is None:
            return

        if event.button() == Qt.LeftButton:

            label_w = self.width()
            label_h = self.height()

            pixmap_w = self.current_pixmap.width()
            pixmap_h = self.current_pixmap.height()

            offset_x = (label_w - pixmap_w) / 2
            offset_y = (label_h - pixmap_h) / 2

            click_x = event.position().x() - offset_x
            click_y = event.position().y() - offset_y

            if (
                    click_x < 0
                    or click_y < 0
                    or click_x >= pixmap_w
                    or click_y >= pixmap_h
            ):
                return

            frame_h, frame_w = self.original_frame.shape[:2]

            image_x = int(click_x * frame_w / pixmap_w)
            image_y = int(click_y * frame_h / pixmap_h)

            self.point_clicked.emit(
                image_x,
                image_y
            )

        elif event.button() == Qt.RightButton:

            self.point_removed.emit()