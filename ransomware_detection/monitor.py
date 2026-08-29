import os

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


class RansomwareMonitor(FileSystemEventHandler):

    def __init__(self, detector):

        super().__init__()

        self.detector = detector

    def on_created(self, event):

        if event.is_directory:
            return

        print(
            "[WATCHDOG] CREATED:",
            event.src_path
        )

        self.detector.add_event(
            "created",
            event.src_path
        )

    def on_modified(self, event):

        if event.is_directory:
            return

        print(
            "[WATCHDOG] MODIFIED:",
            event.src_path
        )

        self.detector.add_event(
            "modified",
            event.src_path
        )

    def on_deleted(self, event):

        if event.is_directory:
            return

        print(
            "[WATCHDOG] DELETED:",
            event.src_path
        )

        self.detector.add_event(
            "deleted",
            event.src_path
        )

    def on_moved(self, event):

        if event.is_directory:
            return

        path = (
            str(event.src_path)
            + " -> "
            + str(event.dest_path)
        )

        print(
            "[WATCHDOG] MOVED:",
            path
        )

        self.detector.add_event(
            "moved",
            path
        )


def start_monitor(folder, detector):

    os.makedirs(
        folder,
        exist_ok=True
    )

    handler = RansomwareMonitor(
        detector
    )

    observer = Observer()

    observer.schedule(
        handler,
        folder,
        recursive=True
    )

    observer.start()

    print(
        "[WATCHDOG] Monitoring:",
        folder
    )

    return observer