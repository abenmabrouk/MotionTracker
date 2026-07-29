class PointsManager:

    def __init__(self):
        self.points = []
        self.point_names = []

    def add_point(
            self,
            x,
            y,
            name=None
    ):
        self.points.append(
            [x, y]
        )

        if name is None:
            name = (
                f"P{len(self.points) - 1}"
            )

        self.point_names.append(
            name
        )

    def clear(self):

        self.points.clear()

    def get_points(self):

        return self.points.copy()

    def get_point_name(
            self,
            point_id
    ):
        return self.point_names[
            point_id
        ]

    def set_point_name(
            self,
            point_id,
            name
    ):
        self.point_names[
            point_id
        ] = name