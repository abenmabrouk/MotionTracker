from PySide6.QtWidgets import QGraphicsScene
from PySide6.QtCore import Signal


class VideoScene(QGraphicsScene):

    point_clicked = Signal(float, float)
    mouse_moved = Signal(float, float)
    mouse_released = Signal()

    def mousePressEvent(self, event):

        pos = event.scenePos()

        self.point_clicked.emit(
            pos.x(),
            pos.y()
        )

        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        pos = event.scenePos()

        self.mouse_moved.emit(
            pos.x(),
            pos.y()
        )

        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self.mouse_released.emit()

        super().mouseReleaseEvent(event)