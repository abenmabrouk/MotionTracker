class TrackSmoother:

    def smooth_tracks(
            self,
            tracks,
            window_size=5
    ):

        if tracks is None:
            return None

        smoothed = []

        num_frames = len(tracks)

        num_points = len(tracks[0])

        half = window_size // 2

        for frame_id in range(num_frames):

            frame_points = []

            for point_id in range(num_points):

                xs = []
                ys = []

                for k in range(
                        max(
                            0,
                            frame_id - half
                        ),
                        min(
                            num_frames,
                            frame_id + half + 1
                        )
                ):

                    x, y = tracks[k][point_id]

                    xs.append(x)
                    ys.append(y)

                frame_points.append(
                    [
                        sum(xs) / len(xs),
                        sum(ys) / len(ys)
                    ]
                )

            smoothed.append(
                frame_points
            )

        return smoothed


