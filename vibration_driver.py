import socket
import time
from typing import Optional, Tuple, Dict, Any, Callable


class VibrationSensorDriver:
    """Driver for connecting to and reading from a vibration sensor."""
    
    def __init__(self, host: str = "127.0.0.1", port: int = 9000):
        """
        Initialize the vibration sensor driver.
        
        Args:
            host: IP address or hostname of the sensor
            port: Port number for the sensor connection
        """
        self.host = host
        self.port = port
        self.sock: Optional[socket.socket] = None
        self.buffer = ""
        self.is_connected = False
        
    def connect(self, timeout: float = 10.0) -> bool:
        """
        Establish connection to the vibration sensor.
        
        Args:
            timeout: Connection timeout in seconds
            
        Returns:
            True if connection successful, False otherwise
        """
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(timeout)
            self.sock.connect((self.host, self.port))
            self.is_connected = True
            print(f"Connected to vibration sensor at {self.host}:{self.port}")
            return True
        except socket.error as e:
            print(f"Connection failed: {e}")
            self.is_connected = False
            return False
            
    def disconnect(self) -> None:
        """Close the connection to the sensor."""
        if self.sock:
            try:
                self.sock.close()
            except:
                pass
            finally:
                self.sock = None
                self.is_connected = False
                print("Disconnected from vibration sensor")
                
    def read_single_reading(self, timeout: float = None) -> Optional[Dict[str, Any]]:
        """
        Read a single complete reading from the sensor.
        
        Args:
            timeout: Optional timeout for the read operation
            
        Returns:
            Dictionary containing parsed sensor data, or None if no complete reading
        """
        if not self.is_connected or not self.sock:
            raise ConnectionError("Not connected to sensor")
            
        if timeout is not None:
            self.sock.settimeout(timeout)
            
        try:
            # Keep reading until we have a complete line
            while "\n" not in self.buffer:
                data = self.sock.recv(1024).decode()
                if not data:  # Connection closed
                    return None
                self.buffer += data
                
            # Extract and parse the line
            line, self.buffer = self.buffer.split("\n", 1)
            
            # Parse the data
            sensor, value, timestamp, status = line.split(",")
            
            return {
                "sensor": sensor,
                "value": float(value),
                "timestamp": float(timestamp),
                "status": status,
                "formatted_timestamp": time.ctime(float(timestamp))
            }
            
        except socket.timeout:
            return None
        except socket.error as e:
            print(f"Socket error: {e}")
            self.is_connected = False
            return None
        except ValueError as e:
            print(f"Data parsing error: {e}")
            return None
            
    def start_continuous_reading(
        self, 
        callback: Optional[Callable[[Dict[str, Any]], None]] = None,
        stop_condition: Optional[Callable[[], bool]] = None
    ) -> None:
        """
        Start continuous reading from the sensor.
        
        Args:
            callback: Optional callback function to process each reading.
                     If not provided, readings will be printed to console.
            stop_condition: Optional function that returns True to stop reading.
        """
        if not self.is_connected or not self.sock:
            raise ConnectionError("Not connected to sensor")
            
        print("Starting continuous reading...")
        
        try:
            while True:
                # Check stop condition
                if stop_condition and stop_condition():
                    break
                    
                # Read a single data point
                reading = self.read_single_reading(timeout=1.0)
                
                if reading:
                    if callback:
                        callback(reading)
                    else:
                        self._print_reading(reading)
                        
        except KeyboardInterrupt:
            print("\nReading stopped by user")
        except Exception as e:
            print(f"Error during continuous reading: {e}")
            
    def _print_reading(self, reading: Dict[str, Any]) -> None:
        """Format and print a single reading."""
        print(
            f"{reading['sensor']:10s} | "
            f"{reading['value']:6.2f} g | "
            f"{reading['formatted_timestamp']} | "
            f"{reading['status']}"
        )
        
    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()
        
    def get_status(self) -> Dict[str, Any]:
        """Get current driver status."""
        return {
            "connected": self.is_connected,
            "host": self.host,
            "port": self.port,
            "buffer_size": len(self.buffer)
        }



