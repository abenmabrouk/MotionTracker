import cv2
import numpy as np
import torch

from cotracker.predictor import CoTrackerPredictor


class CoTrackerTracker:

    def __init__(self):

        self.device = (
            "cuda"
            if torch.cuda.is_available()
            else "cpu"
        )

        print(
            f"CoTracker device: {self.device}"
        )

        self.tracking_width = 640
        self.tracking_height = 360

        self.model = CoTrackerPredictor(
            checkpoint="./checkpoints/scaled_offline.pth",
            offline=True
        )

        self.model = self.model.to(
            self.device
        )

    def load_video(
        self,
        video_path
    ):

        cap = cv2.VideoCapture(
            video_path
        )

        frames = []

        while True:

            success, frame = cap.read()

            if not success:
                break

            frame = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            frame = cv2.resize(
                frame,
                (640, 360)
            )

            frames.append(frame)

        cap.release()

        if len(frames) == 0:
            raise Exception("No frame could be read from the video." )

        video = np.stack(frames)

        video = torch.tensor(
            video,
            dtype=torch.float32
        )

        # T H W C -> T C H W
        video = video.permute(
            0,
            3,
            1,
            2
        )

        # -> B T C H W
        video = video.unsqueeze(0)

        return video.to(
            self.device
        )

    def track(
        self,
        video_path,
        initial_points
    ):

        if len(initial_points) == 0:
            return []

        print(
            "Loading video..."
        )

        cap = cv2.VideoCapture(
            video_path
        )

        original_width = int(
            cap.get(
                cv2.CAP_PROP_FRAME_WIDTH
            )
        )

        original_height = int(
            cap.get(
                cv2.CAP_PROP_FRAME_HEIGHT
            )
        )
        scale_x = (
                self.tracking_width
                / original_width
        )

        scale_y = (
                self.tracking_height
                / original_height
        )
        cap.release()

        video = self.load_video(
            video_path
        )

        print(
            "Video Loaded :",
            video.shape
        )

        queries = []

        for x, y in initial_points:
            queries.append(
                [
                    0,
                    x * scale_x,
                    y * scale_y
                ]
            )

        queries = torch.tensor(
            queries,
            dtype=torch.float32
        )

        queries = queries.unsqueeze(0)

        queries = queries.to(
            self.device
        )

        print(
            "Starting CoTracker...."
        )

        with torch.no_grad():

            pred_tracks, pred_visibility = (
                self.model(
                    video,
                    queries=queries
                )
            )

        print(
            "CoTracker completed."
        )

        pred_tracks = (
            pred_tracks
            .cpu()
            .numpy()
        )

        tracks = []

        num_frames = (
            pred_tracks.shape[1]
        )

        for frame_idx in range(
            num_frames
        ):

            frame_points = (
                pred_tracks[
                    0,
                    frame_idx
                ]
            )
            frame_points[:, 0] /= scale_x
            frame_points[:, 1] /= scale_y

            tracks.append(
                frame_points
            )

        print(
            f"{len(tracks)} frames tracked"
        )

        return tracks

    def track_from_frame(
            self,
            video_path,
            start_frame,
            initial_points
    ):

        if len(initial_points) == 0:
            return []

        cap = cv2.VideoCapture(video_path)

        original_width = int(
            cap.get(
                cv2.CAP_PROP_FRAME_WIDTH
            )
        )

        original_height = int(
            cap.get(
                cv2.CAP_PROP_FRAME_HEIGHT
            )
        )

        scale_x = (
                self.tracking_width
                / original_width
        )

        scale_y = (
                self.tracking_height
                / original_height
        )

        cap.release()

        video = self.load_video(
            video_path
        )

        # on garde uniquement la fin
        video = video[
                :,
                start_frame:,
                :,
                :,
                :
                ]

        queries = []

        for x, y in initial_points:
            queries.append(
                [
                    0,
                    x * scale_x,
                    y * scale_y
                ]
            )

        queries = torch.tensor(
            queries,
            dtype=torch.float32
        )

        queries = queries.unsqueeze(0)

        queries = queries.to(
            self.device
        )

        print(
            f"Retracking from frame {start_frame}"
        )

        with torch.no_grad():

            pred_tracks, pred_visibility = (
                self.model(
                    video,
                    queries=queries
                )
            )

        pred_tracks = (
            pred_tracks
            .cpu()
            .numpy()
        )

        tracks = []

        num_frames = (
            pred_tracks.shape[1]
        )

        for frame_idx in range(
                num_frames
        ):
            frame_points = (
                pred_tracks[
                    0,
                    frame_idx
                ]
            )

            frame_points[:, 0] /= scale_x
            frame_points[:, 1] /= scale_y

            tracks.append(
                frame_points
            )

        print(
            f"{len(tracks)} frames retracked"
        )

        return tracks