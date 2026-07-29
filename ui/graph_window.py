import pyqtgraph as pg

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QComboBox
)

class GraphWindow(QWidget):

    def __init__(self):

        super().__init__()

        self.current_frame_line = (
            pg.InfiniteLine(
                angle=90,
                movable=False,
                pen='y'
            )
        )

        self.point_selector = QComboBox()

        self.setWindowTitle(
            "Tracking Graph"
        )

        self.resize(
            1200,
            700
        )

        layout = QVBoxLayout()

        self.plot_widget = pg.PlotWidget()

        layout.addWidget(
            self.plot_widget
        )

        layout.addWidget(
            self.point_selector
        )

        self.setLayout(layout)

        self.plot_widget.addLegend()




    def show_all_tracks(
            self,
            tracks
    ):
        pg.mkPen(
            color=(255, 0, 0),
            width=2
        )

        self.plot_widget.clear()

        nb_frames = len(
            tracks
        )

        nb_points = len(
            tracks[0]
        )

        frames = list(
            range(nb_frames)
        )

        for point_id in range(
                nb_points
        ):

            xs = []
            ys = []

            for frame_id in range(
                    nb_frames
            ):
                x, y = tracks[
                    frame_id
                ][point_id]

                xs.append(float(x))
                ys.append(float(y))

            self.plot_widget.plot(
                frames,
                xs,
                pen=pg.mkPen(
                    (255, 0, 0),
                    width=2
                ),
                name=f"P{point_id}_X"
            )

            self.plot_widget.plot(
                frames,
                ys,
                name=f"P{point_id}_Y"
            )

        self.plot_widget.setLabel(
            "bottom",
            "Frame"
        )

        self.plot_widget.setLabel(
            "left",
            "Position"
        )

        self.plot_widget.setTitle(
            "Evolution des points"
        )

        self.plot_widget.showGrid(
            x=True,
            y=True
        )


        self.plot_widget.addItem(
            self.current_frame_line
        )

    def update_current_frame(
            self,
            frame_id
    ):

        self.current_frame_line.setPos(
            frame_id
        )