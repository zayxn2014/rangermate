# RangerMate Full-Stack Web Suite

A modern Node.js & HTML/JS platform for study, admin management, and desktop notifications.

---

```bash
npm start
# or: node server.js
```

---

## 📁 Active Files & System Components

| Component / File | Description |
| :--- | :--- |
| [`server.js`](file:///Users/fathima/Programs/RangerMate/rangermate/server.js) | Core Node.js HTTP server managing authentication, API routes, static serving & desktop notifications |
| [`admin/users.json`](file:///Users/fathima/Programs/RangerMate/rangermate/admin/users.json) | Student User accounts database |
| [`admin/admin_users.json`](file:///Users/fathima/Programs/RangerMate/rangermate/admin/admin_users.json) | Administrator accounts database |
| [`assets/js/web_notifications.js`](file:///Users/fathima/Programs/RangerMate/rangermate/assets/js/web_notifications.js) | Frontend client script managing notification drawer, badge pulse & sound chimes |

---

## 🚀 How to Run

### 1. Start the Node.js Server

```bash
npm start
```

Default server port: `http://127.0.0.1:5060`

- **Student Login:** `http://127.0.0.1:5060/login/`
- **Admin Portal:** `http://127.0.0.1:5060/admin/`
- **Admin Sign In:** `http://127.0.0.1:5060/admin/login.html`

---

### 2. Trigger Desktop Notification via API

```bash
curl -X POST http://localhost:5060/notify \
  -H "Content-Type: application/json" \
  -d '{"title": "Study Reminder", "message": "Time to review flashcards!", "sound": "Glass"}'
```
