import time
import random
import serial

# ---------------- Configuration ----------------
# Use a real COM port like "COM4" or a virtual loopback "loop://"
SERIAL_PORT = "COM4"
BAUDRATE = 9600
SAMPLE_INTERVAL = 0.5  # seconds between samples

# Temperature range
LOW_TEMP = 20.0
HIGH_TEMP = 90.0

# ---------------- Setup Serial ----------------
try:
    ser = serial.serial_for_url(SERIAL_PORT, baudrate=BAUDRATE, timeout=1)
except serial.SerialException as e:
    print(f"Failed to open serial port {SERIAL_PORT}: {e}")
    exit(1)

print(f"Temperature Sensor Simulator running on {SERIAL_PORT} (Serial)...")

# ---------------- Main Loop ----------------
try:
    while True:
        # 10% chance of faulty sensor
        if random.random() < 0.1:
            value = 0.0
            status = "FAULTY"
        else:
            value = random.uniform(LOW_TEMP, HIGH_TEMP)
            status = "OK"

        timestamp = time.time()
        message = f"TEMP,{value:.2f},{timestamp},{status}\n"

        ser.write(message.encode())
        ser.flush()  # ensure data is sent immediately

        time.sleep(SAMPLE_INTERVAL)

except KeyboardInterrupt:
    print("\nSimulator stopped by user.")

finally:
    ser.close()
    print("Serial port closed.")
