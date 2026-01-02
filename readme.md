# 📊 Production Line Sensor Monitoring Dashboard

## 1. Overview
This project is a **real-time production line sensor monitoring system** implemented in **Python**. It provides live visualization, alarm handling, and maintenance access for multiple industrial sensors using **Serial (COM)** and **TCP/IP** communication.

The application features:
- Live sensor table with status (OK / WARNING / ALARM)
- Alarm logging and notifications
- Real-time graphs in a separate window
- Maintenance console access

---

## 2. Setup Steps

### 2.1 System Requirements
- **Operating System:** Windows 10 / Windows 11
- **Python Version:** Python 3.9 or higher (64-bit)

---

### 2.2 Install Python
1. Download Python from:
   https://www.python.org/downloads/
2. During installation:
   - ✔ Enable **Add Python to PATH**
   - ✔ Install **pip**

Verify installation:
```bash
python --version
```

---

### 2.3 (Recommended) Create a Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate
```

---

### 2.4 Install Python Dependencies
```bash
pip install -r requirements.txt
```

---

### 2.5 Install Virtual Communication Software

#### 2.5.1 Virtual Serial Port (Required)
Used for **Temperature** and **Flow Rate** sensors.

Recommended tools:
- **com0com** (Free)
- **Virtual Serial Port Driver (Eltima)** (Paid)

Create paired ports, for example:
```
COM2 <-> COM5
COM3 <-> COM6
```

---

#### 2.5.2 TCP Communication
TCP sensors use standard Windows networking.
No additional software is required.

---

## 3. Running Instructions

### 3.1 Project Structure
```
project/
│── main.py
│── requirements.txt
│── README.md
│── vibration_driver.py
│── temperature_driver.py
│── pressure_driver.py
│── humidity_driver.py
│── flowrate_driver.py
│── maintenance_console.py
│── alarm_notifier.py
```

---

### 3.2 Run the Application
```bash
python main.py
```

---

### 3.3 Using the Application
1. Click **Start** to begin monitoring
2. Sensor values update in real time
3. Alarm states are color coded:
   - 🟢 Green: OK
   - 🟡 Yellow: WARNING
   - 🔴 Red: ALARM
4. Click **Open Graphs** to view live charts
5. Click **Maintenance Console** for diagnostics

---

## 4. Communication Protocol Description

### 4.1 Serial Communication Protocol
Used by:
- Temperature Sensor
- Flow Rate Sensor

**Configuration:**
- Baud Rate: 9600
- Data Bits: 8
- Parity: None
- Stop Bits: 1

**Data Format (ASCII):**
```
<SENSOR_NAME>:<VALUE>:<TIMESTAMP>
```

**Example:**
```
TEMP:36.5:2026-01-02 14:25:10
FLOW:8.2:2026-01-02 14:25:11
```

---

### 4.2 TCP Socket Protocol
Used by:
- Vibration Sensor
- Pressure Sensor
- Humidity Sensor

**Protocol:** TCP/IP

**Ports:**
- Vibration: 9000
- Pressure: 9001
- Humidity: 9002

**Message Format (JSON):**
```json
{
  "sensor": "HUMIDITY",
  "value": 55.3,
  "timestamp": "2026-01-02 14:25:10"
}
```

---

### 4.3 Modbus/TCP (Expandable Design)
The system architecture allows future extension to Modbus/TCP.

**Example Register Mapping:**

| Register | Sensor |
|--------|--------|
| 40001 | Temperature |
| 40002 | Pressure |
| 40003 | Humidity |
| 40004 | Flow Rate |

(Modbus is not implemented in the current version.)

---

## 5. API Documentation

### 5.1 Sensor Driver Interface
All sensor drivers implement the same API:

```python
driver.connect()
driver.read_single_reading()
```

---

### 5.2 Sensor Reading Format
```python
{
  "value": float,
  "timestamp": datetime,
  "formatted_timestamp": "YYYY-MM-DD HH:MM:SS"
}
```

---

### 5.3 Alarm Notification API
```python
send_alarm_alert(sensor_name, value)
```

**Description:**
- Sends alarm notifications when limits are exceeded
- Can be extended to email, SMS, or SCADA systems

---

### 5.4 Maintenance Console API
```python
MaintenanceConsole(parent_window)
```

Provides:
- Sensor diagnostics
- Communication testing
- Maintenance access

---

## 6. Alarm Logic

| Condition | Status |
|---------|--------|
| Within limits | OK |
| Within ±10% of limits | WARNING |
| Outside limits | ALARM |

---

## 7. Notes
This project was developed for an **industrial monitoring assignment** and follows best practices for modular design, real-time processing, and e