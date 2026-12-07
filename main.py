import gc

from apps.clock import ClockApp
from apps.notes import NotesApp
from apps.video_player import VideoPlayer
from games.pixel_quest import PixelQuest
from games.forest_run import ForestRun
from lib.storage import mount_sd


APPS = (
    ClockApp(),
    NotesApp(),
    VideoPlayer(),
    PixelQuest(),
    ForestRun(),
)


def main():
    mount_sd()
    gc.collect()

    print("Elijah LilyGO OS")
    print("Installed apps:")
    for app in APPS:
        print(app.icon, app.name)


if __name__ == "__main__":
    main()
