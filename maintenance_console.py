import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, scrolledtext
import logging

class MaintenanceConsole(tk.Toplevel):
    def __init__(self, master, password="admin123"):
        # Prevent multiple instances
        if getattr(master, "_maintenance_console_open", False):
            messagebox.showinfo("Info", "Maintenance Console already open.")
            return

        # Password prompt
        pw = simpledialog.askstring("Access", "Enter maintenance password:", show="*")
        if pw != password:
            logging.warning("Unauthorized access attempt")
            messagebox.showerror("Access Denied", "Incorrect password")
            return

        master._maintenance_console_open = True
        self.master_app = master
        super().__init__(master)
        self.title("Maintenance Console")
        self.geometry("950x700")
        self.protocol("WM_DELETE_WINDOW", self._close)

        # ===== Live Log Viewer =====
        log_frame = ttk.LabelFrame(self, text="Live Log Viewer")
        log_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.log_text = scrolledtext.ScrolledText(log_frame, state=tk.DISABLED, height=15)
        self.log_text.pack(fill="both", expand=True)

        # ===== Live Sensor Snapshot =====
        snap_frame = ttk.LabelFrame(self, text="Live Sensor Snapshot")
        snap_frame.pack(fill="x", padx=10, pady=5)

        self.snapshot = tk.StringVar()
        ttk.Label(snap_frame, textvariable=self.snapshot, justify="left", font=("Courier", 10)).pack(anchor="w", padx=5)

        # ===== Remote Commands =====
        cmd_frame = ttk.LabelFrame(self, text="Remote Commands")
        cmd_frame.pack(fill="x", padx=10, pady=5)

        ttk.Button(cmd_frame, text="Restart Sensors", command=self.restart_sensors).pack(side="left", padx=5)
        ttk.Button(cmd_frame, text="Force Refresh", command=self.force_refresh).pack(side="left", padx=5)
        ttk.Button(cmd_frame, text="Request Snapshot", command=self.request_snapshot).pack(side="left", padx=5)

        # Start the update loop
        self._update()

    def _update(self):
        """Update logs and sensor snapshot every second"""
        try:
            # Update live logs
            logs = self.master_app.log_stream.getvalue()
            self.log_text.config(state=tk.NORMAL)
            self.log_text.delete(1.0, tk.END)
            self.log_text.insert(tk.END, logs)
            self.log_text.see(tk.END)
            self.log_text.config(state=tk.DISABLED)

            # Update live snapshot for all sensors
            lines = []
            for iid in self.master_app.tree.get_children():
                v = self.master_app.tree.item(iid)["values"]
                lines.append(f"{v[0]:12s} | Value: {v[1]:>6} | Status: {v[3]}")
            self.snapshot.set("\n".join(lines))

        except Exception as e:
            logging.error(f"Maintenance console update error: {e}")

        # Schedule next update
        self.after(1000, self._update)

    # ===== Remote Commands =====
    def restart_sensors(self):
        logging.info("Maintenance: Restart Sensors")
        # Reset readings and graphs but keep sensors connected
        self.master_app.reset_readings()

    def force_refresh(self):
        logging.info("Maintenance: Force Refresh")
        # Simply redraw plots and update status
        self.master_app._redraw_plots()
        self.master_app._update_status()

    def request_snapshot(self):
        logging.info("Maintenance: Snapshot Requested")
        for iid in self.master_app.tree.get_children():
            values = self.master_app.tree.item(iid)["values"]
            logging.info(f"Snapshot: {values[0]} = {values[1]} ({values[3]})")

    # ===== Close console =====
    def _close(self):
        self.master_app._maintenance_console_open = False
        self.destroy()
