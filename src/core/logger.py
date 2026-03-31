# src/core/logger.py

import csv
import os
import threading
import time
from datetime import datetime


class CSVLogger(threading.Thread):
    def __init__(self, state, filepath="data/logs/gps_log.csv", interval=1.0):
        super().__init__(daemon=True)
        self.state = state
        self.filepath = filepath
        self.interval = interval
        self.running = False

        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
        self._initialize_file()

    def _initialize_file(self):
        if not os.path.exists(self.filepath):
            with open(self.filepath, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "timestamp_utc",
                    "latitude",
                    "longitude",
                    "speed_knots",
                    "heading",
                    "num_sats",
                    "gps_fix"
                ])

    def run(self):
        self.running = True

        while self.running:
            snapshot = self.state.snapshot()

            with open(self.filepath, "a", newline="") as f:
                writer = csv.writer(f)
                writer.writerow([
                    datetime.utcnow().isoformat(),
                    snapshot.get("latitude"),
                    snapshot.get("longitude"),
                    snapshot.get("speed_knots"),
                    snapshot.get("heading"),
                    snapshot.get("num_sats"),
                    snapshot.get("gps_fix"),
                ])

            time.sleep(self.interval)

    def stop(self):
        self.running = False
