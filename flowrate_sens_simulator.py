import time
import random
import serial

# ---------------- Configuration ----------------
SERIAL_PORT = "COM1"        # Replace with your port
BAUDRATE = 9600
SAMPLE_INTERVAL = 0.5       # seconds between samples

# Flow rate range (L/min)
LOW_FLOW = 0.5
HIGH_FLOW = 15.0

# ---------------- Setup Serial ----------------
try:
    ser = serial.serial_for_url(SERIAL_PORT, baudrate=BAUDRATE, timeout=1)
except serial.SerialException as e:
    print(f"Failed to open serial port {SERIAL_PORT}: {e}")
    exit(1)

print(f"Flow Rate Sensor Simulator running on {SERIAL_PORT}...")

# ---------------- Main Loop ----------------
try:
    while True:
        # 10% chance of faulty reading
        if random.random() < 0.1:
            value = 0.0
            status = "FAULTY"
        else:
            value = random.uniform(LOW_FLOW, HIGH_FLOW)
            status = "OK"

        timestamp = time.time()
        message = f"FLOW,{value:.2f},{timestamp},{status}\n"

        ser.write(message.encode())
        ser.flush()
        time.sleep(SAMPLE_INTERVAL)

except KeyboardInterrupt:
    print("\nSimulator stopped by user.")

finally:
    ser.close()
    print("Serial port closed.")
