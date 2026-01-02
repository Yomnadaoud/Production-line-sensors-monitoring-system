import time
import random
import socket

# ---------------- Configuration ----------------
HOST = "127.0.0.1"     # Localhost
PORT = 9002            # Port to listen on
SAMPLE_INTERVAL = 0.5  # seconds between samples

# Humidity range
LOW_HUM = 20.0
HIGH_HUM = 90.0

# ---------------- Setup Socket ----------------
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server_socket.bind((HOST, PORT))
server_socket.listen(1)

print(f"Humidity Sensor Simulator running on {HOST}:{PORT}... Waiting for connection.")

conn, addr = server_socket.accept()
print(f"Client connected from {addr}")

# ---------------- Main Loop ----------------
try:
    while True:
        # 10% chance of faulty reading
        if random.random() < 0.1:
            value = 0.0
            status = "FAULTY"
        else:
            value = random.uniform(LOW_HUM, HIGH_HUM)
            status = "OK"

        timestamp = time.time()
        message = f"HUM,{value:.2f},{timestamp},{status}\n"

        conn.sendall(message.encode())
        time.sleep(SAMPLE_INTERVAL)

except KeyboardInterrupt:
    print("\nSimulator stopped by user.")

finally:
    conn.close()
    server_socket.close()
    print("Socket closed.")
