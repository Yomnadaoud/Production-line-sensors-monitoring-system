import serial
import time
from datetime import datetime

class TemperatureSensorDriver:
    def __init__(self, port, baudrate=9600):
        if port.upper().startswith("COM") and int(port[3:]) >= 10:
            port = r"\\.\{}".format(port)
        self.port = port
        self.baudrate = baudrate
        self.ser = None

    def connect(self):
        self.ser = serial.Serial(self.port, self.baudrate, timeout=1)
        time.sleep(1)
        return True

    def read_single_reading(self, timeout=1.0):
        if not self.ser:
            return None

        self.ser.timeout = timeout
        line = self.ser.readline().decode(errors="ignore").strip()
        if not line:
            return None

        # Expected: TEMP,25.3,1700000000.12,OK
        parts = line.split(",")
        if len(parts) != 4:
            return None

        _, value, ts, status = parts
        ts = float(ts)

        return {
            "sensor": "Temperature",
            "value": float(value),
            "timestamp": ts,
            "formatted_timestamp": datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S"),
            "status": status
        }

    def disconnect(self):
        if self.ser:
            self.ser.close()
            self.ser = None
