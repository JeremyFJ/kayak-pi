import glob
import time
import os


def find_sensor():
    devices = glob.glob('/sys/bus/w1/devices/28-*')
    if not devices:
        print("❌ No DS18B20 sensor found.")
        return None

    print(f"✅ Found sensor: {devices[0]}")
    return os.path.join(devices[0], 'w1_slave')


def read_temp(device_file):
    try:
        with open(device_file, 'r') as f:
            lines = f.readlines()
    except Exception as e:
        print("❌ Error reading device file:", e)
        return None

    if lines[0].strip()[-3:] != 'YES':
        print("⚠ CRC check failed")
        return None

    temp_pos = lines[1].find('t=')
    if temp_pos != -1:
        temp_string = lines[1][temp_pos+2:]
        temp_c = float(temp_string) / 1000.0
        return temp_c

    print("⚠ Temperature marker not found")
    return None


def main():
    device_file = find_sensor()
    if not device_file:
        return

    print("Reading temperature every 2 seconds...\n")

    while True:
        temp_c = read_temp(device_file)

        if temp_c is not None:
            temp_f = temp_c * 9/5 + 32
            print(f"{temp_c:.3f} °C | {temp_f:.3f} °F")
        else:
            print("No valid reading")

        time.sleep(2)


if __name__ == "__main__":
    main()