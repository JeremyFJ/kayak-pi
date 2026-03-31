# src/core/state.py

from dataclasses import dataclass, field
from threading import Lock
from datetime import datetime


@dataclass
class SystemState:
    # Raw GPS
    latitude: float = None
    longitude: float = None
    speed_knots: float = None
    heading: float = None
    num_sats: int = None
    gps_fix: bool = False

    # Temperature
    water_temp_c: float = None
    water_temp_f: float = None

    # Derived navigation
    drift_bearing: float = None
    drift_speed_knots: float = None
    trip_distance_m: float = 0.0

    last_update: datetime = None

    _lock: Lock = field(default_factory=Lock, init=False, repr=False)

    def update(self, **kwargs):
        with self._lock:
            for key, value in kwargs.items():
                setattr(self, key, value)
            self.last_update = datetime.utcnow()

    def snapshot(self):
        with self._lock:
            return {
                "latitude": self.latitude,
                "longitude": self.longitude,
                "speed_knots": self.speed_knots,
                "heading": self.heading,
                "num_sats": self.num_sats,
                "gps_fix": self.gps_fix,
                "water_temp_c": self.water_temp_c,
                "water_temp_f": self.water_temp_f,
                "drift_bearing": self.drift_bearing,
                "drift_speed_knots": self.drift_speed_knots,
                "trip_distance_m": self.trip_distance_m,
                "last_update": self.last_update.isoformat() if self.last_update else None,
            }
