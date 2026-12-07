from apps.app import App


class VideoPlayer(App):
    name = "Videos"
    icon = "V"

    def run(self):
        print("MJPEG AVI player placeholder")
        print("Copy silent MJPEG AVI files to /sd/videos")
