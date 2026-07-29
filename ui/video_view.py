from PySide6.QtWidgets import QGraphicsView
from PySide6.QtCore import Qt


class VideoView(QGraphicsView):

    def __init__(self, scene):
        super().__init__(scene)

        self.zoom_factor = 1.15

        self.setDragMode(
            QGraphicsView.NoDrag
        )

        self.setRenderHints(
            self.renderHints()
        )

    def wheelEvent(self, event):

        if event.angleDelta().y() > 0:

            self.scale(
                self.zoom_factor,
                self.zoom_factor
            )

        else:

            self.scale(
                1 / self.zoom_factor,
                1 / self.zoom_factor
            )

    def mousePressEvent(self, event):

        if event.button() == Qt.MiddleButton:

            self.setDragMode(
                QGraphicsView.ScrollHandDrag
            )

        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):

        if event.button() == Qt.MiddleButton:

            self.setDragMode(
                QGraphicsView.NoDrag
            )

        super().mouseReleaseEvent(event)

    def resizeEvent(
            self,
            event
    ):

        super().resizeEvent(
            event
        )

        self.fitInView(
            self.sceneRect(),
            Qt.KeepAspectRatio
        )