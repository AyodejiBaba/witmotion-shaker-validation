import serial

PORT = "/dev/tty.usbmodem5AAB0182251"
BAUD = 9600

ser = serial.Serial(PORT, BAUD, timeout=1)

print("Reading raw data... Press CTRL+C to stop.")

while True:
    data = ser.read(33)
    if data:
        print(data)