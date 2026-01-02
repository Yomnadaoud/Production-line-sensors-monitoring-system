# alarm_notifier.py
import logging
from plyer import notification

def send_alarm_alert(sensor_name, value):
    """Send desktop notification for alarm"""
    msg = f"ALARM! Sensor: {sensor_name}, Value: {value:.2f}"
    logging.warning(msg)
    try:
        notification.notify(
            title="Sensor Alarm",
            message=msg,
            timeout=0.01  # seconds
        )
    except Exception as e:
        logging.error(f"Failed to send desktop notification: {e}")
