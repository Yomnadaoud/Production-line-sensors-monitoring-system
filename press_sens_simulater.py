import socket
import time
import random
from datetime import datetime

HOST = "127.0.0.1"
PORT = 9001   # Pressure sensor port

LOW_PRESSURE = 1.0     # bar
HIGH_PRESSURE = 10.0   # bar

def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((HOST, PORT))
        server.listen(1)
        print("Pressure Sensor Simulator running...")
        conn, addr = server.accept()
        print(f"Connected to {addr}")

        with conn:
            while True:
                value = random.uniform(0.5, 11.0)
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                message = f"{value:.2f},{timestamp}\n"
                conn.sendall(message.encode())

                time.sleep(0.5)

if __name__ == "__main__":
    main()
