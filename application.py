import time
import threading
import tkinter as tk
from tkinter import ttk
import logging
import io
from collections import deque
from datetime import datetime
from queue import Queue, Empty

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from vibration_driver import VibrationSensorDriver
from temperature_driver import TemperatureSensorDriver
from pressure_driver import PressureSensorDriver
from humidity_driver import HumiditySensorDriver
from flowrate_driver import FlowRateSensorDriver

from maintenance_console import MaintenanceConsole
from alarm_notifier import send_alarm_alert

# ===== Logging =====
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
log_stream = io.StringIO()
log_handler = logging.StreamHandler(log_stream)
logging.getLogger().addHandler(log_handler)

# ===== Sensor Limits =====
VIB_LIMITS = {"LOW": 0.2, "HIGH": 5.0}
TEMP_LIMITS = {"LOW": 10.0, "HIGH": 80.0}
PRES_LIMITS = {"LOW": 1.0, "HIGH": 10.0}
HUM_LIMITS = {"LOW": 20.0, "HIGH": 80.0}      # Humidity %
FLOW_LIMITS = {"LOW": 0.5, "HIGH": 15.0}      # L/min
WARNING_MARGIN = 0.1

# ===== Main Application =====
class SensorMonitoringApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Production Line Sensor Dashboard")
        self.geometry("1200x700")  # smaller main window
        self.resizable(False, False)

        self.log_stream = log_stream
        self.running = False
        self._maintenance_console_open = False

        # ===== Drivers =====
        self.vibration_driver = VibrationSensorDriver("127.0.0.1", 9000)
        self.temperature_driver = TemperatureSensorDriver("COM3", 9600)
        self.pressure_driver = PressureSensorDriver("127.0.0.1", 9001)
        self.humidity_driver = HumiditySensorDriver("127.0.0.1", 9002)
        self.flowrate_driver = FlowRateSensorDriver("COM2", 9600)

        # ===== Data Buffers =====
        self.vib_data = deque(maxlen=200)
        self.temp_data = deque(maxlen=200)
        self.pres_data = deque(maxlen=200)
        self.hum_data = deque(maxlen=200)
        self.flow_data = deque(maxlen=200)
        self.update_queue = Queue()

        # ===== UI =====
        self._build_ui()

    def _build_ui(self):
        ttk.Label(self, text="Production Line Sensor Dashboard",
                  font=("Segoe UI", 16, "bold")).pack(pady=10)

        self.global_status = tk.Label(self, text="SYSTEM STATUS: OK",
                                      font=("Segoe UI", 12, "bold"),
                                      bg="green", fg="white")
        self.global_status.pack(fill="x", padx=20)

        # ===== Sensor Table =====
        frame = ttk.LabelFrame(self, text="Live Sensors")
        frame.pack(fill="x", padx=20, pady=10)
        cols = ("Sensor", "Value", "Timestamp", "Status")
        self.tree = ttk.Treeview(frame, columns=cols, show="headings", height=6)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, anchor="center", width=250)

        sensors = [
            ("VIB", "Vibration"),
            ("TEMP", "Temperature"),
            ("PRES", "Pressure"),
            ("HUM", "Humidity"),
            ("FLOW", "Flow Rate")
        ]
        for iid, name in sensors:
            self.tree.insert("", "end", iid=iid, values=(name, "-", "-", "OK"))

        self.tree.pack(fill="x")
        self.tree.tag_configure("OK", background="#c8f7c5")
        self.tree.tag_configure("WARN", background="#fff3b0")
        self.tree.tag_configure("ALARM", background="#f7c5c5")

        # ===== Alarm Log =====
        alarm_frame = ttk.LabelFrame(self, text="Alarm Log")
        alarm_frame.pack(fill="both", expand=True, padx=20, pady=10)
        self.alarm_tree = ttk.Treeview(alarm_frame, columns=("Time", "Sensor", "Value", "Type"),
                                       show="headings", height=6)
        for c in ("Time", "Sensor", "Value", "Type"):
            self.alarm_tree.heading(c, text=c)
            self.alarm_tree.column(c, anchor="center", width=250)
        self.alarm_tree.pack(fill="both", expand=True)

        # ===== Controls =====
        ctrl = ttk.Frame(self)
        ctrl.pack(pady=10)
        ttk.Button(ctrl, text="Start", command=self.start_monitoring).grid(row=0, column=0, padx=10)
        ttk.Button(ctrl, text="Stop", command=self.stop_monitoring).grid(row=0, column=1, padx=10)
        ttk.Button(ctrl, text="Reset Readings", command=self.reset_readings).grid(row=0, column=2, padx=10)
        ttk.Button(ctrl, text="Maintenance Console",
                   command=self.open_maintenance_console).grid(row=0, column=3, padx=10)
        ttk.Button(ctrl, text="Open Graphs", command=self.open_graphs_window).grid(row=0, column=4, padx=10)

    # ===== Monitoring =====
    def start_monitoring(self):
        if self.running:
            return

        # Connect sensors
        for driver in [self.vibration_driver, self.temperature_driver, 
                       self.pressure_driver, self.humidity_driver, self.flowrate_driver]:
            driver.connect()

        self.running = True
        logging.info("Monitoring started")

        sensors = [
            (self.vibration_driver, "VIB", "Vibration", VIB_LIMITS, self.vib_data),
            (self.temperature_driver, "TEMP", "Temperature", TEMP_LIMITS, self.temp_data),
            (self.pressure_driver, "PRES", "Pressure", PRES_LIMITS, self.pres_data),
            (self.humidity_driver, "HUM", "Humidity", HUM_LIMITS, self.hum_data),
            (self.flowrate_driver, "FLOW", "Flow Rate", FLOW_LIMITS, self.flow_data)
        ]
        for driver, iid, name, limits, buffer in sensors:
            threading.Thread(target=self._sensor_thread,
                             args=(driver, iid, name, limits, buffer), daemon=True).start()

        self.after(100, self._process_queue)

    def stop_monitoring(self):
        self.running = False
        logging.info("Monitoring paused")

    def _sensor_thread(self, driver, iid, name, limits, buffer):
        while True:
            if not self.running:
                time.sleep(0.2)
                continue
            reading = driver.read_single_reading()
            if reading:
                buffer.append(reading["value"])
                self.update_queue.put((iid, name, reading, limits))
            time.sleep(0.1)

    def _process_queue(self):
        while True:
            try:
                iid, name, data, limits = self.update_queue.get_nowait()
                self._process_sensor(iid, name, data, limits)
            except Empty:
                break
        if hasattr(self, "graph_window") and self.graph_window.winfo_exists():
            self._update_graphs()
        self.after(100, self._process_queue)

    def _process_sensor(self, iid, name, data, limits):
        val = data["value"]
        ts = data["formatted_timestamp"]

        low, high = limits["LOW"], limits["HIGH"]
        warn_low = low + (high - low) * WARNING_MARGIN
        warn_high = high - (high - low) * WARNING_MARGIN

        if val < low or val > high:
            status = "ALARM"
            self._log_alarm(name, val)
        elif val <= warn_low or val >= warn_high:
            status = "WARN"
        else:
            status = "OK"

        self.tree.item(iid, values=(name, f"{val:.2f}", ts, status), tags=(status,))
        self._update_status()

    def _log_alarm(self, name, value):
        t = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.alarm_tree.insert("", "end", values=(t, name, f"{value:.2f}", "EXEDDED LIMIT"))
        send_alarm_alert(name, value)

    def _update_status(self):
        statuses = [self.tree.item(i)["values"][3] for i in self.tree.get_children()]
        if "ALARM" in statuses:
            self.global_status.config(text="SYSTEM STATUS: ALARM", bg="red")
        elif "WARN" in statuses:
            self.global_status.config(text="SYSTEM STATUS: WARNING", bg="orange")
        else:
            self.global_status.config(text="SYSTEM STATUS: OK", bg="green")

    def reset_readings(self):
        for buffer in [self.vib_data, self.temp_data, self.pres_data, self.hum_data, self.flow_data]:
            buffer.clear()
        for iid in self.tree.get_children():
            name = self.tree.item(iid)["values"][0]
            self.tree.item(iid, values=(name, "-", "-", "OK"), tags=("OK",))
        for row in self.alarm_tree.get_children():
            self.alarm_tree.delete(row)
        self._update_status()
        logging.info("Readings reset")

    def open_maintenance_console(self):
        MaintenanceConsole(self)

    # ===== Graphs Window =====
    def open_graphs_window(self):
        if hasattr(self, "graph_window") and self.graph_window.winfo_exists():
            self.graph_window.lift()
            return

        self.graph_window = tk.Toplevel(self)
        self.graph_window.title("Sensor Graphs")
        self.graph_window.geometry("1000x600")
        self.graph_window.minsize(800, 500)

        self.graph_figs = {}
        self.graph_axes = {}

        sensors = [
            ("Vibration (g)", self.vib_data),
            ("Temperature (°C)", self.temp_data),
            ("Pressure (bar)", self.pres_data),
            ("Humidity (%)", self.hum_data),
            ("Flow Rate (L/min)", self.flow_data)
        ]

        for i, (title, buffer) in enumerate(sensors):
            row = i // 2
            col = i % 2
            frame = ttk.Frame(self.graph_window)
            frame.grid(row=row, column=col, sticky="nsew", padx=10, pady=10)
            self.graph_window.grid_rowconfigure(row, weight=1)
            self.graph_window.grid_columnconfigure(col, weight=1)

            fig = Figure(figsize=(5, 3))
            ax = fig.add_subplot(111)
            ax.set_title(title)
            canvas = FigureCanvasTkAgg(fig, frame)
            canvas.get_tk_widget().pack(fill="both", expand=True)

            self.graph_figs[title] = fig
            self.graph_axes[title] = ax

        self._update_graphs()

    def _update_graphs(self):
        for title, ax in self.graph_axes.items():
            ax.clear()
            # Map title to corresponding data buffer
            if "Vibration" in title:
                data = self.vib_data
            elif "Temperature" in title:
                data = self.temp_data
            elif "Pressure" in title:
                data = self.pres_data
            elif "Humidity" in title:
                data = self.hum_data
            elif "Flow" in title:
                data = self.flow_data
            else:
                data = deque()
            ax.plot(list(data))
            ax.set_title(title)
            self.graph_figs[title].canvas.draw()


if __name__ == "__main__":
    app = SensorMonitoringApp()
    app.mainloop()
