class EditingHandler:
    def __init__(self, main_window:"MainWindow"):
        self.main = main_window



    def find_nearest_point(
            self,
            x,
            y
    ):

        points = self.main.points_manager.get_points()

        if len(points) == 0:
            return None

        nearest_id = None

        min_distance = 999999

        for i, (px, py) in enumerate(points):

            distance = (
                               (px - x) ** 2 +
                               (py - y) ** 2
                       ) ** 0.5

            if distance < min_distance:
                min_distance = distance

                nearest_id = i

        if min_distance < 20:
            return nearest_id

        return None

    def add_point(self, x, y):

        # Mode édition tracking
        if self.main.tracks is not None:
            self.main.select_tracked_point(
                x,
                y
            )

            return

        point_id = self.find_nearest_point(
            x,
            y
        )

        # Nouveau point
        if point_id is None:

            self.main.points_manager.add_point(
                x,
                y
            )

            new_id = (
                    len(
                        self.main.points_manager.points
                    ) - 1
            )

            self.main.selected_point = new_id

            self.main.selected_connection = None

            self.main.log(
                f"Point created : P{new_id}"
            )

            self.main.refresh_structure_panel()

            frame = (
                self.main.video_loader.get_current_frame()
            )

            if frame is not None:
                self.main.display_frame(
                    frame
                )

            return

        # Point existant
        if point_id not in self.main.selected_points:
            self.main.selected_points.append(
                point_id
            )

        self.main.selected_point = point_id

        if len(self.main.selected_points) == 1:

            self.main.log(
                f"First point selected : P{point_id}"
            )

        elif len(self.main.selected_points) == 2:

            self.main.create_connection()

        frame = (
            self.main.video_loader.get_current_frame()
        )

        if frame is not None:
            self.main.display_frame(
                frame
            )



