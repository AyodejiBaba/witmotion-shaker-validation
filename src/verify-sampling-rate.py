import serial
import time

PORT = '/dev/tty.usbmodem5AAB0182251'

def send_cmd(ser, cmd, label, delay=0.4):
    ser.write(cmd)
    print(f"  → {label}")
    time.sleep(delay)

# ── Step 1: At 9600, set rate + baud rate + save ──
ser = serial.Serial(PORT, 9600, timeout=1)
time.sleep(0.5)
print("Connected at 9600\n")

print("=== Configuring device ===")
send_cmd(ser, bytes([0xFF, 0xAA, 0x69, 0x88, 0xB5]), "UNLOCK",        delay=0.5)
send_cmd(ser, bytes([0xFF, 0xAA, 0x03, 0x09, 0x00]), "RATE = 100Hz",  delay=0.5)
send_cmd(ser, bytes([0xFF, 0xAA, 0x04, 0x05, 0x00]), "BAUD = 115200", delay=0.5)
send_cmd(ser, bytes([0xFF, 0xAA, 0x00, 0x00, 0x00]), "SAVE",          delay=0.5)

ser.close()
print("\nReopening at 115200...")
time.sleep(1.5)  # give device time to reboot with new settings

# ── Step 2: Verify at 115200 ──
ser = serial.Serial(PORT, 115200, timeout=1)
time.sleep(0.5)
ser.reset_input_buffer()

start = time.time()
count = 0
buf = b''

while time.time() - start < 3:
    chunk = ser.read(ser.in_waiting or 1)
    if chunk:
        buf += chunk
    i = 0
    while i < len(buf) - 1:
        if buf[i] == 0x55 and buf[i+1] in (0x51, 0x52, 0x53, 0x54):
            count += 1
            i += 11
        else:
            i += 1
    buf = b''

ser.close()

rate = count / 3
print(f"Packets: {count}, Rate: {rate:.1f} Hz")

if rate > 80:
    print("✓ 100Hz confirmed at 115200 — done!")
elif rate > 25:
    print("~ Higher than before but not 100Hz — baud changed but rate didn't fully stick")
elif rate > 8:
    print("⚠ Low rate — baud change may not have applied")
else:
    print("✗ No data — device may still be on 9600, run diagnostic to check")