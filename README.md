# 🏠 Home Automation Using AI

**College:** A. Y. Dadabhai Technical Institute  
**Team Members:** Vaghela Moksh · Parmar Jeet · Rathod Priyam · Shravan Jaydeep · Patel Veer  
**Year:** 2024–25 | Diploma Final Year Project

---

## 📋 Project Overview

A fully functional **smart home automation system** with an AI/rule-based decision engine, built using Python Flask, SQLite, and a responsive HTML/CSS/JS frontend. Simulates IoT devices (lights, fans, AC, door locks, cameras) and automates them intelligently based on sensor inputs.

---

## 🗂️ Folder Structure

```
HomeAutomationAI/
│
├── app.py              ← Flask web server & API routes
├── database.py         ← SQLite DB setup & all queries
├── ai_engine.py        ← AI rule-based automation engine
├── requirements.txt    ← Python dependencies
├── README.md           ← This file
│
├── templates/
│   └── index.html      ← Main dashboard (Single Page App)
│
├── static/
│   ├── style.css       ← Responsive UI styles
│   └── script.js       ← Frontend JavaScript logic
│
└── docs/
    └── project_report.md ← Full project report
```

---

## ⚙️ Setup & Run

### Step 1 — Install Python (3.8 or higher)
Download from: https://www.python.org/downloads/

### Step 2 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 3 — Run the application
```bash
python app.py
```

### Step 4 — Open in browser
```
http://127.0.0.1:5000
```

> The SQLite database (`home_automation.db`) is created automatically on first run.

---

## 🤖 AI Automation Rules

| Rule | Trigger | Action |
|------|---------|--------|
| R1   | Temperature ≥ 30°C | Turn ON fans |
| R1b  | Temperature ≥ 35°C | Turn ON AC |
| R2   | Motion at night (7PM–6AM) | Turn ON lights |
| R3   | No motion for 5+ minutes | Turn OFF auto lights |
| R4   | Temperature ≤ 22°C | Turn OFF AC and fans |
| R5   | 7+ devices ON at once | Log energy alert |

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/devices` | Get all device states |
| POST | `/api/device/toggle` | Toggle a device ON/OFF |
| GET | `/api/sensors` | Get sensor readings |
| GET | `/api/logs` | Get activity logs |
| POST | `/api/ai/run` | Trigger AI cycle manually |
| GET | `/api/energy` | Get energy stats |
| GET | `/api/ai/recommendations` | Get energy-saving tips |

---

## 🔧 Technologies Used

- **Backend:** Python 3, Flask 3.x
- **Database:** SQLite (via Python's built-in `sqlite3`)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Fonts:** Google Fonts (Inter, Space Grotesk)
- **Icons:** Material Icons Round
- **AI:** Rule-based automation engine (no external ML library needed)

---

## 📱 Features

- ✅ Real-time device toggle dashboard
- ✅ Live sensor simulation (temperature, motion, humidity, light)
- ✅ AI automation engine with 5 rules
- ✅ Activity logs for all actions
- ✅ Energy consumption monitoring
- ✅ Per-device power tracking
- ✅ Energy-saving recommendations
- ✅ Responsive UI (works on mobile, tablet, desktop)
- ✅ Auto-refresh every 15 seconds
- ✅ Temperature gauge visualization

---

## 👥 Team Contributions

| Member | Contribution |
|--------|-------------|
| Vaghela Moksh | Backend (Flask, API routes) |
| Parmar Jeet | Database design & queries |
| Rathod Priyam | AI Engine & automation rules |
| Shravan Jaydeep | Frontend HTML & CSS |
| Patel Veer | JavaScript & integration testing |
