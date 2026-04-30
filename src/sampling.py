import serial
import time
import numpy as np

PORT = "/dev/tty.usbmodem5AAB0182251"
BAUD = 9600

def send_command(ser, cmd, delay=0.3):
    ser.write(cmd)
    time.sleep(delay)

def measure_sampling_rate(ser, sample_count=300):
    timestamps = []
    buffer = bytearray()

    while len(timestamps) < sample_count:
        data = ser.read(256)
        if data:
            buffer.extend(data)

        while len(buffer) >= 11:
            if buffer[0] != 0x55:
                buffer.pop(0)
                continue

            frame = buffer[:11]

            # Count acceleration frames only: 0x55 0x51
            if frame[1] == 0x51:
                timestamps.append(time.time())

            buffer = buffer[11:]

    timestamps = np.array(timestamps)
    dt = np.diff(timestamps)
    return 1 / np.mean(dt)

print("Opening serial...")
ser = serial.Serial(PORT, BAUD, timeout=1)
time.sleep(1)

print("Unlocking sensor...")
send_command(ser, bytes([0xFF, 0xAA, 0x69, 0x88, 0xB5]))

print("Setting output rate to 200 Hz...")
send_command(ser, bytes([0xFF, 0xAA, 0x03, 0x0B, 0x00]))

print("Saving config...")
send_command(ser, bytes([0xFF, 0xAA, 0x00, 0x00, 0x00]))

time.sleep(1)

print("Measuring sampling rate...")
fs = measure_sampling_rate(ser)

ser.close()

print("\n=== SAMPLING RATE RESULT ===")
print(f"Estimated sampling rate: {fs:.2f} Hz")