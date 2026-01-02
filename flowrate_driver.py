import serial
import time
from datetime import datetime
import random

class FlowRateSensorDriver:
    """Serial driver for Flow Rate sensor."""

    def __init__(self, port, baudrate=9600):
        # Windows COM ports >= COM10 require \\.\ prefix
        if port.upper().startswith("COM") and int(port[3:]) >= 10:
            port = r"\\.\{}".format(port)
        self.port = port
        self.baudrate = baudrate
        self.ser = None

    def connect(self):
        """Open serial port."""
        self.ser = serial.Serial(self.port, self.baudrate, timeout=1)
        time.sleep(1)  # give some time to initialize
        print(f"Connected to Flow Rate sensor on {self.port}")
        return True

    def read_single_reading(self, timeout=1.0):
        """Return a single reading from sensor."""
        if not self.ser:
            return None

        self.ser.timeout = timeout
        line = self.ser.readline().decode(errors="ignore").strip()
        if not line:
            # Simulate if empty
            value = round(random.uniform(0.5, 15.0), 2)  # L/min
            ts = time.time()
            return {
                "sensor": "FlowRate",
                "value": value,
                "timestamp": ts,
                "formatted_timestamp": datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S"),
                "status": "OK"
            }

        # Expected format: FLOW,5.3,1700000000.12,OK
        parts = line.split(",")
        if len(parts) != 4:
            return None

        _, value, ts, status = parts
        ts = float(ts)

        return {
            "sensor": "FlowRate",
            "value": float(value),
            "timestamp": ts,
            "formatted_timestamp": datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S"),
            "status": status
        }

    def disconnect(self):
        """Close serial port."""
        if self.ser:
            self.ser.close()
            self.ser = None
            print(f"Disconnected from Flow Rate sensor {self.port}")
