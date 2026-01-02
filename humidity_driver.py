import socket
import time
from typing import Optional, Dict, Any, Callable
import random

class HumiditySensorDriver:
    """Driver for connecting to a humidity sensor."""

    def __init__(self, host: str = "127.0.0.1", port: int = 9002):
        self.host = host
        self.port = port
        self.sock: Optional[socket.socket] = None
        self.buffer = ""
        self.is_connected = False

    def connect(self, timeout: float = 10.0) -> bool:
        """Simulate connection."""
        # Simulate a real connection; for now always succeed
        self.is_connected = True
        print(f"Connected to Humidity sensor at {self.host}:{self.port}")
        return True

    def disconnect(self):
        """Disconnect sensor."""
        self.is_connected = False
        print("Disconnected from Humidity sensor")

    def read_single_reading(self, timeout: float = None) -> Optional[Dict[str, Any]]:
        """Simulate reading a single humidity value."""
        if not self.is_connected:
            return None
        value = round(random.uniform(20.0, 90.0), 2)  # humidity %
        timestamp = time.time()
        return {
            "sensor": "Humidity",
            "value": value,
            "timestamp": timestamp,
            "status": "OK",
            "formatted_timestamp": time.ctime(timestamp)
        }

    def get_status(self) -> Dict[str, Any]:
        return {"connected": self.is_connected, "host": self.host, "port": self.port}
