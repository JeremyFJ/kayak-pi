# src/core/navigation.py

import math
from collections import deque


class NavigationEngine:
    def __init__(self, state, smoothing_window=5):
        self.state = state
        self.prev_lat = None
        self.prev_lon = None
        self.total_distance_m = 0.0

        self.speed_buffer = deque(maxlen=smoothing_window)
    def reset_trip(self):
        self.total_distance_m = 0.0
        self.prev_lat = None
        self.prev_lon = None

        self.state.update(
            trip_distance_m=0.0,
            drift_speed_knots=0.0,
            drift_bearing=None
        )
    # ---------------------------
    # Geometry helpers
    # ---------------------------

    @staticmethod
    def haversine(lat1, lon1, lat2, lon2):
        R = 6371000  # Earth radius in meters
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        dphi = math.radians(lat2 - lat1)
        dlambda = math.radians(lon2 - lon1)

        a = math.sin(dphi/2)**2 + \
            math.cos(phi1) * math.cos(phi2) * math.sin(dlambda/2)**2

        return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1-a))

    @staticmethod
    def bearing(lat1, lon1, lat2, lon2):
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        dlambda = math.radians(lon2 - lon1)

        x = math.sin(dlambda) * math.cos(phi2)
        y = math.cos(phi1)*math.sin(phi2) - \
            math.sin(phi1)*math.cos(phi2)*math.cos(dlambda)

        bearing = math.degrees(math.atan2(x, y))
        return (bearing + 360) % 360

    # ---------------------------
    # Update navigation metrics
    # ---------------------------

    def update(self):
        snapshot = self.state.snapshot()

        lat = snapshot.get("latitude")
        lon = snapshot.get("longitude")

        if not lat or not lon:
            return

        if self.prev_lat is not None:

            # Distance traveled
            distance = self.haversine(self.prev_lat, self.prev_lon, lat, lon)
            self.total_distance_m += distance

            # Movement bearing
            movement_bearing = self.bearing(
                self.prev_lat, self.prev_lon, lat, lon
            )

            # Speed smoothing
            raw_speed = snapshot.get("speed_knots") or 0
            self.speed_buffer.append(raw_speed)
            smoothed_speed = sum(self.speed_buffer) / len(self.speed_buffer)

            self.state.update(
                drift_bearing=movement_bearing,
                drift_speed_knots=smoothed_speed,
                trip_distance_m=self.total_distance_m
            )

        self.prev_lat = lat
        self.prev_lon = lon

