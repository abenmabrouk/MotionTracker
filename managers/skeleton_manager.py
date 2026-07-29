class SkeletonManager:

    def __init__(self):
        self.connections = []

    def add_connection(
            self,
            point_a,
            point_b
    ):

        if point_a == point_b:
            return

        if (
                (point_a, point_b) in self.connections
                or
                (point_b, point_a) in self.connections
        ):
            return

        self.connections.append(
            (point_a, point_b)
        )

    def remove_connection(
        self,
        point_a,
        point_b
    ):

        if (
            point_a,
            point_b
        ) in self.connections:

            self.connections.remove(
                (
                    point_a,
                    point_b
                )
            )

    def get_connections(self):
        return self.connections

    def clear(self):
        self.connections.clear()