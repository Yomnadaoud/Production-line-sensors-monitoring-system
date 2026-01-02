import socket
import time

class PressureSensorDriver:
    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.sock = None

        # Alarm limits
        self.LOW_LIMIT = 1.0
        self.HIGH_LIMIT = 10.0

    def connect(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.connect((self.host, self.port))
        self.sock.settimeout(1)
        return True

    def disconnect(self):
        if self.sock:
            self.sock.close()
            self.sock = None

    def read_single_reading(self, timeout=1.0):
        if not self.sock:
            return None

        self.sock.settimeout(timeout)
        try:
            data = self.sock.recv(1024).decode().strip()
            if not data:
                return None

            value_str, timestamp = data.split(",")
            value = float(value_str)

            status = self._evaluate_status(value)

            return {
                "value": value,
                "formatted_timestamp": timestamp,
                "status": status
            }

        except Exception:
            return None

    def _evaluate_status(self, value):
        if value < self.LOW_LIMIT or value > self.HIGH_LIMIT:
            return "RED"
        elif value < self.LOW_LIMIT + 1 or value > self.HIGH_LIMIT - 1:
            return "YELLOW"
        else:
            return "GREEN"
