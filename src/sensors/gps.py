# src/sensors/gps.py

import serial
import pynmea2
import threading


class GPSSensor(threading.Thread):
    def __init__(self, state, port="/dev/ttyACM0", baudrate=9600):
        super().__init__(daemon=True)
        self.state = state
        self.port = port
        self.baudrate = baudrate
        self.running = False

    def run(self):
        self.running = True

        try:
            with serial.Serial(self.port, self.baudrate, timeout=1) as ser:
                while self.running:
                    line = ser.readline().decode("ascii", errors="ignore").strip()

                    if not line.startswith("$"):
                        continue

                    try:
                        msg = pynmea2.parse(line)

                        if msg.sentence_type == "RMC":
                            if msg.status == "A":  # Active fix
                                self.state.update(
                                    latitude=msg.latitude,
                                    longitude=msg.longitude,
                                    speed_knots=float(msg.spd_over_grnd) if msg.spd_over_grnd else 0.0,
                                    heading=float(msg.true_course) if msg.true_course else None,
                                    gps_fix=True,
                                )
                            else:
                                self.state.update(gps_fix=False)

                        if msg.sentence_type == "GGA":
                            self.state.update(
                                num_sats=int(msg.num_sats) if msg.num_sats else 0
                            )

                    except pynmea2.ParseError:
                        continue

        except serial.SerialException as e:
            print(f"GPS Serial error: {e}")

    def stop(self):
        self.running = False
