import subprocess
import sys

files = [
    "vibr_sens_socket_simulator.py",
    "temp_sens_serial_simulator.py",
    "press_sens_simulater.py",
    "humidity_sens_simulator.py",
    "flowrate_sens_simulator.py",
    "flowrate_driver.py",
    "humidity_driver.py",
    "application.py",
    "maintenance_console.py",

]

processes = []

for f in files:
    processes.append(
        subprocess.Popen([sys.executable, f])
    )

print("All processes started. Press Ctrl+C to stop.")

try:
    for p in processes:
        p.wait()
except KeyboardInterrupt:
    for p in processes:
        p.terminate()
