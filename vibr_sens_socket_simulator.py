import socket
import time
import random

# ******************************
# VIBRATION SENSOR CLASS
# ******************************
class VibrationSensor:
    def __init__(self, low=0.0, high=5.0):
        self.low = low
        self.high = high

    def read(self):
        # 10% chance of faulty sensor
        if random.random() < 0.1:
            return 0.0, time.time(), "FAULTY"

        value = random.uniform(self.low, self.high)
        return value, time.time(), "OK"

    def to_message(self):
        value, timestamp, status = self.read()
        return f"VIBRATION,{value:.2f},{timestamp},{status}\n"


# -------------------------------
# TCP SENSOR SIMULATOR
# -------------------------------
HOST = "127.0.0.1"
PORT = 9000

sensor = VibrationSensor()

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen(1)

print("Vibration Sensor Simulator running...")
conn, addr = server.accept()
print("Client connected:", addr)

while True:
    message = sensor.to_message()
    conn.sendall(message.encode())
    time.sleep(0.5)   # 2 updates per second
