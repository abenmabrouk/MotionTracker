import cv2

class VideoLoader:


    def __init__(self):

        self.video_path = None
        self.cap = None

    def load_video(self, path):
        self.video_path = path

        self.cap = cv2.VideoCapture(path)

        if not self.cap.isOpened():

            raise Exception(
                "Failed to open the video"
            )

        success, frame = self.cap.read()

        if not success:

            raise Exception(
                "Failed to read video frame."
            )

        return frame

    def get_frame_count(self):

        return int(
            self.cap.get(
                cv2.CAP_PROP_FRAME_COUNT
            )
        )

    def get_fps(self):

        return self.cap.get(
            cv2.CAP_PROP_FPS
        )

    def read_next_frame(self):

        success, frame = self.cap.read()

        if not success:
            return None

        return frame

    def set_frame_position(self, index):

        self.cap.set(
            cv2.CAP_PROP_POS_FRAMES,
            index
        )

    def get_video_path(self):
        return self.video_path

    def get_current_frame(self):

        if self.cap is None:
            return None

        current_pos = int(
            self.cap.get(
                cv2.CAP_PROP_POS_FRAMES
            )
        )

        self.cap.set(
            cv2.CAP_PROP_POS_FRAMES,
            max(0, current_pos - 1)
        )

        ret, frame = self.cap.read()

        self.cap.set(
            cv2.CAP_PROP_POS_FRAMES,
            current_pos
        )

        if not ret:
            return None

        return frame