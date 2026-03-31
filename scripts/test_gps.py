import time
from src.core.state import SystemState
from src.sensors.gps import GPSSensor
from src.core.logger import CSVLogger


def main():
    state = SystemState()

    gps = GPSSensor(state)
    logger = CSVLogger(state, filepath="data/logs/gps_log.csv", interval=1.0)

    gps.start()
    logger.start()

    try:
        while True:
            print(state.snapshot())
            time.sleep(1)

    except KeyboardInterrupt:
        print("Stopping...")
        gps.stop()
        logger.stop()


if __name__ == "__main__":
    main()
