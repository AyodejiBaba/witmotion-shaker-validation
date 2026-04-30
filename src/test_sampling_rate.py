import serial
import time

# Change COM port to your device, e.g. /dev/tty.usbserial-XXXX
ser = serial.Serial('/dev/tty.usbmodem5AAB0182251', 9600)

# Step 1: Set baud rate to 115200
# FF AA 04 07 00
ser.write(bytes([0xFF, 0xAA, 0x04, 0x07, 0x00]))
time.sleep(0.1)
ser.write(bytes([0xFF, 0xAA, 0x00, 0x00, 0x00]))  # save
time.sleep(0.1)

# Now reopen at 115200
ser.close()
ser = serial.Serial('/dev/tty.usbmodem5AAB0182251', 115200)

# Step 2: Set output rate to 200Hz
# FF AA 03 0B 00
ser.write(bytes([0xFF, 0xAA, 0x03, 0x0B, 0x00]))
time.sleep(0.1)
ser.write(bytes([0xFF, 0xAA, 0x00, 0x00, 0x00]))  # save

ser.close()
print("Done — sensor now at 115200 baud, 200Hz")