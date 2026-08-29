from collections import deque
from datetime import datetime
from pathlib import Path
import threading


class BehaviourDetector:

    SUSPICIOUS_EXTENSIONS = {
        ".locked",
        ".encrypted",
        ".enc",
        ".crypt",
        ".ransom",
        ".wncry",
        ".locky"
    }

    def __init__(self):
        self.events = deque(maxlen=1000)
        self.suspicious_files = deque(maxlen=100)
        self.lock = threading.Lock()

    def is_suspicious_file(self, path):

        if not path:
            return False

        extension = Path(str(path)).suffix.lower()

        print(
            f"[CHECK] {path} -> {extension}"
        )

        return extension in self.SUSPICIOUS_EXTENSIONS

    def add_event(
        self,
        event_type,
        path="",
        process="Unknown"
    ):

        suspicious = self.is_suspicious_file(path)

        event = {
            "time": datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            "type": event_type,
            "path": str(path),
            "process": process,
            "suspicious": suspicious
        }

        with self.lock:

            self.events.append(event)

            if suspicious:
                self.suspicious_files.append(event)

        print(
            f"[EVENT] {event}"
        )

        return self.calculate_risk()

    def calculate_risk(self):

        with self.lock:
            recent = list(self.events)[-100:]

        score = 0
        reasons = []

        suspicious_count = sum(
            1
            for event in recent
            if event["suspicious"]
        )

        modifications = sum(
            1
            for event in recent
            if event["type"] in [
                "created",
                "modified"
            ]
        )

        renames = sum(
            1
            for event in recent
            if event["type"] == "moved"
        )

        if suspicious_count > 0:

            score += 40

            reasons.append(
                f"{suspicious_count} suspicious file(s) detected"
            )

        if modifications >= 20:

            score += 30

            reasons.append(
                "Rapid file modifications detected"
            )

        if modifications >= 50:

            score += 20

            reasons.append(
                "Large number of files modified"
            )

        if renames >= 10:

            score += 20

            reasons.append(
                "Mass file renaming detected"
            )

        score = min(score, 100)

        if score >= 70:
            level = "HIGH RISK"

        elif score >= 40:
            level = "SUSPICIOUS"

        else:
            level = "SAFE"

        return {
            "score": score,
            "level": level,
            "reasons": reasons
        }

    def get_recent_events(self, limit=30):

        with self.lock:

            return list(
                self.events
            )[-limit:][::-1]

    def get_suspicious_files(self):

        with self.lock:

            return list(
                self.suspicious_files
            )[::-1]