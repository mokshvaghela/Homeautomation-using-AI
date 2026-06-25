# Project Report

## Home Automation Using AI

---

**College:** A. Y. Dadabhai Technical Institute  
**Department:** Computer Engineering / Electronics  
**Project Title:** Home Automation Using AI  
**Team Members:** Vaghela Moksh · Parmar Jeet · Rathod Priyam · Shravan Jaydeep · Patel Veer  
**Academic Year:** 2024–25

---

## 1. Introduction

Home automation refers to the use of technology to automate and control home appliances, systems, and devices remotely or automatically. The concept of a "smart home" has evolved significantly over the past decade, driven by advances in IoT (Internet of Things), wireless communication, and artificial intelligence.

This project, **"Home Automation Using AI"**, presents a complete simulation of an intelligent home control system. It combines a Python-based web server, a SQLite database, and a rule-based AI engine to demonstrate how modern homes can become energy-efficient, secure, and convenient through automation.

The system simulates devices such as lights, fans, air conditioners, door locks, and cameras. An AI engine monitors virtual sensors and makes automated decisions — turning devices on or off based on temperature, motion, and time-of-day conditions — without requiring manual intervention.

---

## 2. Problem Statement

Modern homes consume large amounts of electricity due to human negligence — lights left ON in empty rooms, fans running when not needed, ACs cooling unoccupied spaces. Manual control of all devices is inefficient, and there is no central system to monitor energy consumption or make intelligent decisions.

**This project addresses:**
- The lack of centralized device management in typical homes
- Wasteful energy consumption caused by manual, unoptimized control
- The absence of context-aware automation (based on temperature and motion)
- No real-time visibility into home energy usage

---

## 3. Objectives

1. Build a centralized smart home dashboard accessible via web browser
2. Simulate IoT devices (light, fan, AC, locks, cameras)
3. Implement a rule-based AI engine to automate device control
4. Store all device states and activity logs in a SQLite database
5. Provide real-time energy consumption monitoring
6. Generate AI-powered energy-saving recommendations
7. Make the entire system run locally without any cloud dependency

---

## 4. System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     WEB BROWSER (Client)                │
│   HTML Dashboard │ JavaScript API calls │ CSS Styling   │
└────────────────────────────┬────────────────────────────┘
                             │ HTTP (REST API)
                             ▼
┌─────────────────────────────────────────────────────────┐
│                  FLASK WEB SERVER (app.py)               │
│   Routes: /api/devices, /api/sensors, /api/ai/run ...   │
└────────┬──────────────────────────────────┬─────────────┘
         │                                  │
         ▼                                  ▼
┌─────────────────────┐         ┌───────────────────────┐
│   database.py        │         │    ai_engine.py        │
│   SQLite CRUD ops    │◄───────►│    Rule-based AI       │
│   Devices, Sensors   │         │    R1–R5 automation    │
│   Logs, Energy       │         │    Recommendations     │
└─────────────────────┘         └───────────────────────┘
         │
         ▼
┌─────────────────────┐
│  home_automation.db  │
│  (SQLite Database)   │
│  Tables:             │
│  - devices           │
│  - sensors           │
│  - activity_logs     │
│  - energy_stats      │
└─────────────────────┘
```

---

## 5. Flowchart — System Operation

```
START
  │
  ▼
Initialize Database (tables + seed data)
  │
  ▼
Start Flask Web Server
  │
  ├──► Start Background Sensor Simulation Thread
  │         │
  │         ▼ (every 10 seconds)
  │    Generate random Temperature (18–40°C)
  │    Generate random Motion (0 or 1)
  │    Update sensors in DB
  │    Call AI Engine → run_automation()
  │         │
  │         └──► Check Rules R1–R5
  │               │
  │               ├── R1: Temp ≥ 30? → Turn ON Fans
  │               ├── R1b: Temp ≥ 35? → Turn ON AC
  │               ├── R2: Motion + Night? → Turn ON Lights
  │               ├── R3: No motion 5 min? → Turn OFF Lights
  │               ├── R4: Temp ≤ 22? → Turn OFF AC/Fans
  │               └── R5: 7+ ON? → Log Energy Alert
  │
  ▼
User Opens Dashboard (browser)
  │
  ▼
Fetch Devices + Sensors + Energy → Display
  │
  ├── Manual Toggle → POST /api/device/toggle → Update DB → Log
  ├── AI Trigger → POST /api/ai/run → Show actions
  ├── View Logs → GET /api/logs
  └── View Energy → GET /api/energy

LOOP (auto-refresh every 15s)
```

---

## 6. Data Flow Diagram (DFD)

### Level 0 — Context Diagram

```
                    ┌─────────────────┐
    Commands        │                 │   Status / Logs
   ────────────────►│  HOME AUTO AI   ├──────────────────►
                    │     SYSTEM      │
   ◄────────────────│                 │◄──────────────────
    Reports/Alerts  └─────────────────┘   Sensor Input
         User                                Sensors
```

### Level 1 — Main Processes

```
User ──────────────► [1.0 Manage Devices] ──────────► Device DB
                              │
                              ▼
Sensors ───────────► [2.0 Read Sensors]   ──────────► Sensor DB
                              │
                              ▼
                     [3.0 AI Automation]  ──────────► Log DB
                              │
                              ▼
                     [4.0 Energy Monitor] ──────────► Energy DB
                              │
                              ▼
                     [5.0 Report / Alert] ──────────► User
```

---

## 7. Technology Used

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Backend | Python 3.x | Core programming language |
| Web Framework | Flask 3.x | HTTP server, routing, REST API |
| Database | SQLite (sqlite3) | Lightweight embedded database |
| Frontend | HTML5 | Page structure and layout |
| Styling | CSS3 | Responsive design, animations |
| Logic | Vanilla JavaScript | Dynamic UI, API calls |
| AI/Logic | Python (custom rules) | Automation decision engine |
| Fonts | Google Fonts | Inter, Space Grotesk typography |
| Icons | Material Icons | UI iconography |

---

## 8. Features

### Core Features
- **10 Simulated Devices:** Lights (×3), Fans (×2), AC, Door Locks (×2), Camera, TV
- **4 Sensors:** Temperature, Motion, Humidity, Light Level
- **5 AI Rules:** Automatic device control based on environment
- **Activity Logging:** Every action stored with timestamp
- **Energy Monitor:** Real-time wattage estimation per device

### AI Features
- Rule R1: High temperature triggers fans and AC
- Rule R2: Motion detection at night triggers lights
- Rule R3: No motion timeout turns off lights
- Rule R4: Cool temperature turns off AC/fans
- Rule R5: Overconsumption energy alert

### UI Features
- Dark theme responsive dashboard
- Single-page navigation (no page reloads)
- Live clock and system status indicator
- Temperature gauge with SVG animation
- Per-device energy consumption bars
- Toast notifications for user feedback
- Mobile-responsive sidebar

---

## 9. Advantages

1. **Energy Efficient:** Devices turn off automatically when not needed
2. **Centralized Control:** All devices visible and controllable from one dashboard
3. **No Cloud Dependency:** Runs entirely on local network
4. **Extensible:** Easy to add new devices or AI rules
5. **Lightweight:** Only Flask required; SQLite is built into Python
6. **Educational:** Clean code structure makes it ideal for learning
7. **Real-time:** Sensor simulation and auto-refresh keep data live

---

## 10. Limitations

1. **Simulated Hardware:** Does not connect to real IoT hardware (Raspberry Pi, Arduino)
2. **Single User:** No multi-user authentication or access control
3. **Rule-Based AI:** Does not use machine learning; decisions are fixed rules
4. **No Remote Access:** Accessible only on local network (no HTTPS/VPN)
5. **No Mobile App:** Web dashboard only; no native Android/iOS app
6. **No Scheduling:** Cannot schedule devices for specific times (future scope)

---

## 11. Future Scope

1. **Real Hardware Integration:** Connect to Raspberry Pi GPIO, ESP8266/ESP32, or Arduino via serial/MQTT
2. **Machine Learning:** Replace rule-based engine with a trained ML model that learns usage patterns
3. **Voice Control:** Integrate with Google Assistant or Amazon Alexa via IFTTT or custom webhooks
4. **Mobile App:** Build a companion React Native / Flutter app
5. **Remote Access:** Deploy on cloud (Heroku, Railway) with HTTPS and authentication
6. **Scheduling:** Add a cron-based device scheduling feature
7. **Multi-user:** Implement user accounts, roles (admin/guest), and session management
8. **Notifications:** Push notifications or SMS/email alerts for security events

---

## 12. Conclusion

The **"Home Automation Using AI"** project successfully demonstrates how a smart home system can be built using accessible, open-source technologies. The combination of Flask, SQLite, and a rule-based AI engine provides a realistic simulation of an intelligent home controller that:

- Saves energy by automatically turning off idle devices
- Improves security by monitoring motion and controlling locks
- Provides transparency through detailed activity logs
- Gives users full manual override capability

This project serves as a strong foundation for real-world IoT deployment and demonstrates core concepts of web development, database management, and AI-driven automation. The team gained hands-on experience with full-stack development, REST API design, and embedded decision logic.

---

## References

1. Flask Documentation — https://flask.palletsprojects.com
2. SQLite Documentation — https://www.sqlite.org/docs.html
3. Python Documentation — https://docs.python.org
4. MDN Web Docs (HTML/CSS/JS) — https://developer.mozilla.org
5. IoT Home Automation Concepts — IEEE Xplore Digital Library
6. Material Design Icons — https://fonts.google.com/icons

---

*Report prepared by the project team — A. Y. Dadabhai Technical Institute, 2024–25*
