from tracking.cotracker_tracker import CoTrackerTracker
from tracking.smoother import TrackSmoother


class TrackingHandler:

    def __init__(self, main_window: "MainWindow"):
        self.main = main_window
        self.tracker = CoTrackerTracker()
        self.smoother = TrackSmoother()



    def run_tracking(self):
        points = self.main.points_manager.get_points()

        if len(points) == 0:
            return

        self.main.log("Tracking Points ...")

        # Reset anciennes corrections
        self.main.corrected_frames = {}

        self.main.tracking_errors = []

        self.main.fixed_errors = set()

        self.main.tracks = (
            self.tracker.track(
                self.main.video_loader.get_video_path(),
                points
            )
        )

        self.main.log(
            "Tracking finished"
        )

        self.main.log(
            f"Nbr. frames tracked : {len(self.main.tracks)}"
        )

        self.main.slider.setValue(0)

        frame = (
            self.main.video_loader.get_current_frame()
        )

        if frame is not None:
            self.main.display_frame(
                frame
            )

        self.main.visualize_button.setEnabled(
            True
        )

        self.main.blender_button.setEnabled(
            True
        )

        self.main.smooth_button.setEnabled(
            True
        )



    def show_tracking_graph(self):

        if self.main.tracks is None:
            return

        self.main.graph_window.show_all_tracks(
            self.main.tracks
        )

        self.main.graph_window.show()

    def smooth_animation(self):

        if self.main.tracks is None:
            return

        self.main.log(
            "Smoothing animation..."
        )

        self.main.tracks = (
            self.smoother.smooth_tracks(
                self.main.tracks,
                window_size=5
            )
        )

        frame = (
            self.main.video_loader.get_current_frame()
        )

        if frame is not None:
            self.main.display_frame(frame)

        self.main.log(
            "Smoothing finished"
        )
