import serial
import csv
import time
from datetime import datetime

# =========================
# USER SETTINGS
# =========================

PORT = "/dev/tty.usbmodem5AAB0182251"
BAUD = 9600

TEST_DURATION = 60  # seconds
CSV_FILE = "witmotion_acceleration_no_vibration_50Hz_60s_log.csv"

G_TO_MS2 = 9.80665


# =========================
# HELPER FUNCTIONS
# =========================

def bytes_to_int16(low, high):
    value = (high << 8) | low
    if value >= 32768:
        value -= 65536
    return value


def verify_checksum(frame):
    return (sum(frame[:10]) & 0xFF) == frame[10]


def decode_acceleration(frame):
    ax_raw = bytes_to_int16(frame[2], frame[3])
    ay_raw = bytes_to_int16(frame[4], frame[5])
    az_raw = bytes_to_int16(frame[6], frame[7])

    ax_g = ax_raw / 32768 * 16
    ay_g = ay_raw / 32768 * 16
    az_g = az_raw / 32768 * 16

    return ax_g, ay_g, az_g


def decode_gyro(frame):
    gx_raw = bytes_to_int16(frame[2], frame[3])
    gy_raw = bytes_to_int16(frame[4], frame[5])
    gz_raw = bytes_to_int16(frame[6], frame[7])

    gx = gx_raw / 32768 * 2000
    gy = gy_raw / 32768 * 2000
    gz = gz_raw / 32768 * 2000

    return gx, gy, gz


def decode_angle(frame):
    roll_raw = bytes_to_int16(frame[2], frame[3])
    pitch_raw = bytes_to_int16(frame[4], frame[5])
    yaw_raw = bytes_to_int16(frame[6], frame[7])

    roll = roll_raw / 32768 * 180
    pitch = pitch_raw / 32768 * 180
    yaw = yaw_raw / 32768 * 180

    return roll, pitch, yaw


# =========================
# MAIN LOGGER
# =========================

def main():
    print("Opening serial port...")
    print(f"Port: {PORT}")
    print(f"Baud: {BAUD}")
    print(f"Duration: {TEST_DURATION} seconds")
    print(f"CSV file: {CSV_FILE}")

    ser = serial.Serial(PORT, BAUD, timeout=1)

    buffer = bytearray()
    start_time = time.time()

    latest = {
        "ax_g": None,
        "ay_g": None,
        "az_g": None,
        "ax_ms2": None,
        "ay_ms2": None,
        "az_ms2": None,
        "gx_dps": None,
        "gy_dps": None,
        "gz_dps": None,
        "roll_deg": None,
        "pitch_deg": None,
        "yaw_deg": None,
    }

    with open(CSV_FILE, "w", newline="") as f:
        writer = csv.writer(f)

        writer.writerow([
            "time_s",
            "timestamp",
            "ax_g", "ay_g", "az_g",
            "ax_ms2", "ay_ms2", "az_ms2",
            "gx_dps", "gy_dps", "gz_dps",
            "roll_deg", "pitch_deg", "yaw_deg"
        ])

        print("Logging started...")
        print("Auto-stops after 60 seconds.\n")

        try:
            while True:
                elapsed = time.time() - start_time

                if elapsed >= TEST_DURATION:
                    print("\nTest duration reached. Stopping...")
                    break

                data = ser.read(128)

                if data:
                    buffer.extend(data)

                while len(buffer) >= 11:
                    elapsed = time.time() - start_time

                    if elapsed >= TEST_DURATION:
                        print("\nTest duration reached. Stopping...")
                        break

                    # Find frame header 0x55
                    if buffer[0] != 0x55:
                        buffer.pop(0)
                        continue

                    frame = buffer[:11]

                    if not verify_checksum(frame):
                        buffer.pop(0)
                        continue

                    frame_type = frame[1]
                    timestamp = datetime.now().isoformat(timespec="milliseconds")

                    if frame_type == 0x51:
                        ax_g, ay_g, az_g = decode_acceleration(frame)

                        latest["ax_g"] = ax_g
                        latest["ay_g"] = ay_g
                        latest["az_g"] = az_g

                        latest["ax_ms2"] = ax_g * G_TO_MS2
                        latest["ay_ms2"] = ay_g * G_TO_MS2
                        latest["az_ms2"] = az_g * G_TO_MS2

                        writer.writerow([
                            round(elapsed, 3),
                            timestamp,
                            latest["ax_g"], latest["ay_g"], latest["az_g"],
                            latest["ax_ms2"], latest["ay_ms2"], latest["az_ms2"],
                            latest["gx_dps"], latest["gy_dps"], latest["gz_dps"],
                            latest["roll_deg"], latest["pitch_deg"], latest["yaw_deg"]
                        ])

                        f.flush()

                        print(
                            f"{elapsed:6.2f}s | "
                            f"Ax={latest['ax_g']:+.4f} g, "
                            f"Ay={latest['ay_g']:+.4f} g, "
                            f"Az={latest['az_g']:+.4f} g | "
                            f"Ax={latest['ax_ms2']:+.3f} m/s², "
                            f"Ay={latest['ay_ms2']:+.3f} m/s², "
                            f"Az={latest['az_ms2']:+.3f} m/s²"
                        )

                    elif frame_type == 0x52:
                        gx, gy, gz = decode_gyro(frame)
                        latest["gx_dps"] = gx
                        latest["gy_dps"] = gy
                        latest["gz_dps"] = gz

                    elif frame_type == 0x53:
                        roll, pitch, yaw = decode_angle(frame)
                        latest["roll_deg"] = roll
                        latest["pitch_deg"] = pitch
                        latest["yaw_deg"] = yaw

                    buffer = buffer[11:]

        except KeyboardInterrupt:
            print("\nLogging stopped manually.")

        finally:
            ser.close()
            print(f"CSV saved as: {CSV_FILE}")


if __name__ == "__main__":
    main()