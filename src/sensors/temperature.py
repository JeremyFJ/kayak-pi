# src/sensors/temperature.py

import glob
import time
import threading


class TemperatureSensor(threading.Thread):
    def __init__(self, state, interval=2.0):
        super().__init__(daemon=True)
        self.state = state
        self.interval = interval
        self.running = False

        device_folder = glob.glob('/sys/bus/w1/devices/28-*')
        if not device_folder:
            raise RuntimeError("No DS18B20 sensor found")

        self.device_file = device_folder[0] + '/w1_slave'

    def read_temp(self):
        with open(self.device_file, 'r') as f:
            lines = f.readlines()

        if lines[0].strip()[-3:] != 'YES':
            return None

        temp_pos = lines[1].find('t=')
        if temp_pos != -1:
            temp_string = lines[1][temp_pos+2:]
            temp_c = float(temp_string) / 1000.0
            return temp_c

        return None

    def run(self):
        self.running = True

        while self.running:
            temp_c = self.read_temp()

            if temp_c is not None:
                self.state.update(
                    water_temp_c=temp_c,
                    water_temp_f=temp_c * 9/5 + 32
                )

            time.sleep(self.interval)

    def stop(self):
        self.running = False