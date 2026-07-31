# RangerMate In-App Web Notification System

A Python & HTML/JS notification engine that manages in-app notifications displayed exclusively inside the **RangerMate HTML Web Application Notification Bell drawer**, featuring the official **RangerMate logo icon** on every notification card.

---
python3 -m http.server 8000 --bind 127.0.0.1 -d rangermate

## 📁 Active Files

| File | Description |
| :--- | :--- |
| [`server/bridge_server.py`](file:///Users/fathima/RangerMate/rangermate/server/bridge_server.py) | Main Python bridge server serving `/employee/notification`, `/api/notify` & `/api/chat` |
| [`server/web_notif_server.py`](file:///Users/fathima/RangerMate/rangermate/server/web_notif_server.py) | Core notification request handler & OpenAI proxy server logic |
| [`server/notifier.py`](file:///Users/fathima/RangerMate/rangermate/server/notifier.py) | Python module & CLI for sending in-app notifications directly to the web app bell drawer |
| [`server/pomodoro_notifier.py`](file:///Users/fathima/RangerMate/rangermate/server/pomodoro_notifier.py) | Focus & Pomodoro timer sending break reminders to the Notification Bell |
| [`server/task_reminder.py`](file:///Users/fathima/RangerMate/rangermate/server/task_reminder.py) | Task reminder scheduler sending study alerts to the Notification Bell |
| [`assets/js/web_notifications.js`](file:///Users/fathima/RangerMate/rangermate/assets/js/web_notifications.js) | Frontend client script managing the notification drawer, badge pulse, & sound chime |

---

## 🚀 How to Run

### 1. Start the In-App Web Notification & AI Server

```bash
python3 rangermate/server/bridge_server.py
```

---

### 2. Send Notification to Web App Bell Drawer via CLI

```bash
python3 rangermate/server/notifier.py -t "Study Reminder" -m "Time to review 15 new flashcards!" -c "Study"
```

---

### 3. Send Notification in Python Code

```python
from rangermate.server.notifier import send_notification

send_notification(
    title="RangerMate Goal",
    message="You completed 3 study modules today!",
    category="Study"
)
```

---

### 4. View Notifications in Web App

Open [`home.html`](file:///Users/fathima/RangerMate/rangermate/home.html) and click the **Notification Bell icon** (top-right) to view all notifications with the RangerMate Logo!
