import cv2
import numpy as np


class OpticalFlowTracker:

    def track(self, video_path, initial_points):

        cap = cv2.VideoCapture(video_path)

        success, first_frame = cap.read()

        if not success:
            raise Exception("Impossible de lire la vidéo")

        prev_gray = cv2.cvtColor(
            first_frame,
            cv2.COLOR_BGR2GRAY
        )

        points = np.array(
            initial_points,
            dtype=np.float32
        ).reshape(-1, 1, 2)

        tracks = []

        tracks.append(
            points.reshape(-1, 2).copy()
        )

        lk_params = dict(
            winSize=(21, 21),
            maxLevel=3,
            criteria=(
                cv2.TERM_CRITERIA_EPS
                | cv2.TERM_CRITERIA_COUNT,
                30,
                0.01
            )
        )

        while True:

            success, frame = cap.read()

            if not success:
                break

            gray = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2GRAY
            )

            next_points, status, error = (
                cv2.calcOpticalFlowPyrLK(
                    prev_gray,
                    gray,
                    points,
                    None,
                    **lk_params
                )
            )

            points = next_points

            tracks.append(
                points.reshape(-1, 2).copy()
            )

            prev_gray = gray

        cap.release()

        return tracks