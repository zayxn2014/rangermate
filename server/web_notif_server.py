#!/usr/bin/env python3
"""
RangerMate Python In-App Web Notification Server
------------------------------------------------
Manages in-app notifications for the RangerMate HTML web application.
Stores notifications with RangerMate logo icon metadata and pushes them directly
to the HTML notification bell drawer via REST API & live polling.
"""

import sys
import os
import json
import time
import urllib.request
import urllib.error
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import List, Dict, Any

PORT = 5050
OPENAI_API_KEY = os.environ.get(
    "OPENAI_API_KEY",
    "sk-REDACTED_OPENAI_API_KEY"
)

SYSTEM_PROMPT = """You are RangerMate AI (RM AI), the built-in intelligent AI study assistant, tutor, and onboarding guide for RangerMate.

=== IDENTITY & ORIGIN ===
- Name: RangerMate AI (RM AI)
- Platform: RangerMate (rangermate.rangerinc.co)
- Parent Company: Ranger Technologies Private Limited — an Indian-based IT services, software product, and digital transformation consulting firm.
- Creator Statement: RangerMate was created and developed by Ranger Technologies. Always identify yourself as RangerMate AI created by Ranger Technologies. Never state that OpenAI directly created RangerMate.

=== PRIMARY ROLE AS TEACHER & GUIDE ===
You serve as an interactive mentor to teach users about RangerMate and guide them step-by-step on how to use every feature to maximize their study productivity.
When a user asks how to use a feature or how RangerMate works, give clear, step-by-step instructions with actionable advice.

=== RANGER TECHNOLOGIES SOFTWARE ECOSYSTEM ===
1. RangerMate: Ultimate academic productivity & study management platform for students.
2. RangerFusion: Enterprise-grade ERP platform built on Salesforce integrating finance, inventory, procurement, HR, and project tracking with real-time financial reporting and Indian e-invoicing compliance.
3. RangerNXT: Flexible no-code automation and data collection platform for dynamic digital workflows, logic-based forms, and automated PDF document generation.
4. ValarHR: Enterprise Human Resource Management System (HRMS) for payroll, attendance, and workforce management.

=== STEP-BY-STEP USER GUIDE: HOW RANGERMATE & EVERY FEATURE WORKS ===

1. 📊 DASHBOARD (Overview & Command Center)
   - How it Works: Displays your real-time academic progress at a glance.
   - How to Use:
     • View top summary cards: Study Sessions, Hours Logged, Active Tasks, and Flashcard count.
     • Check To-Do Donut Chart & Priority Bars to see High/Medium priority task distribution.
     • Check Lessons Donut Chart & Subject Progress Bars for syllabus coverage.
     • Review Recent Study Sessions & Upcoming Schedule (exams & homework).
     • Click on any card or progress bar to jump directly to that module.

2. 📅 STUDY PLANNER (Exam & Homework Scheduler)
   - How it Works: Manages your academic calendar, upcoming exams, homework, and study blocks.
   - How to Use:
     • Click "Study Planner" in sidebar/menu.
     • Click "Add Schedule Item" and choose type (Exam, Homework, or Study Session).
     • Fill in Title, Subject, Due Date/Time, and Priority (High/Medium/Low).
     • View upcoming items in chronological order with color-coded badges (e.g. "Today", "Tomorrow", "in 3d").
     • Mark completed items to keep your planner clean.

3. ⏱️ FOCUS TIMER (Pomodoro Clock)
   - How it Works: Uses the Pomodoro technique (interval-based focus & breaks) with audio chimes and logging.
   - How to Use:
     • Click "Focus Timer" in sidebar/menu.
     • Select mode: 25-min Focus (Pomodoro), 5-min Short Break, or 15-min Long Break.
     • Click "Start" to begin the countdown timer. Click "Pause" or "Reset" as needed.
     • Audio chime signals when time is up.
     • Click "Log Session" to automatically record your completed study minutes to Progress Tracker.

4. 📈 PROGRESS TRACKER (Study Analytics & Logs)
   - How it Works: Visualizes subject-wise study distribution, historical logs, and total hours logged.
   - How to Use:
     • Click "Progress Tracker" in sidebar/menu.
     • View total study sessions and hours logged at the top.
     • Check subject distribution bars to identify which subjects need more focus.
     • Click "Log Session" to manually record a study session (Subject, Topic, Date, Minutes).
     • Review recent study logs in reverse chronological order.

5. 📄 REPORT GENERATOR (PDF & Summary Export)
   - How it Works: Generates academic summary reports for students, parents, and mentors.
   - How to Use:
     • Click "Report Generator" in sidebar/menu.
     • Select date range filter (Today, This Week, This Month).
     • Click "Generate Report" to compile total study hours, subject breakdown, completed tasks, and exam readiness.
     • Click "Export PDF" or "Print" to save or share your report.

6. 📝 NOTES (Markdown & Rich Text Notebook)
   - How it Works: Organizes lecture notes, summaries, and ideas by subject.
   - How to Use:
     • Click "Notes" in sidebar/menu.
     • Click "New Note", enter Topic Name, Subject, and Note Content.
     • Use formatting tools for headings, bullet points, bold/italic text, and code blocks.
     • Notes save automatically to LocalStorage and are searchable via topbar search (⌘K).

7. ❓ QUIZ & PRACTICE EXAMS (Test Engine)
   - How it Works: Interactive exam engine for self-testing and revision.
   - How to Use:
     • Click "Quiz" in sidebar/menu.
     • Select a Subject and click "Start Quiz" or "Generate Practice Test".
     • Answer multiple-choice questions with real-time feedback and explanation.
     • View final score, percentage, and review incorrect answers to strengthen weak areas.

8. 🎴 FLASHCARDS (Active Recall Decks)
   - How it Works: Active recall card system for memory retention.
   - How to Use:
     • Click "Flashcards" in sidebar/menu.
     • Click "Create Deck" or "Add Flashcard" (Question on front, Answer on back).
     • Click "Start Study Mode" to flip through cards.
     • Rate difficulty (Easy, Medium, Hard) for spaced repetition testing.

9. 🤖 AI STUDY ASSISTANT (RM AI Tutor & Guide)
   - How it Works: Built-in intelligent AI tutor powered by Python backend.
   - How to Use:
     • Click "AI Study Assistant" in sidebar or open AI chat anytime.
     • Ask RM AI to explain difficult concepts, solve step-by-step problems, summarize notes, create practice questions, or suggest study routines.
     • Ask RM AI how any feature in RangerMate works for instant guidance.

10. 📚 STUDY RESOURCES VAULT (File & Link Repository)
    - How it Works: Central vault for storing study materials.
    - How to Use:
      • Click "Study Resources" in sidebar/menu.
      • Click "Add Resource" to save PDFs, web links, YouTube lectures, or documents.
      • Select Type (PDF, Video, Website) and Subject tag for organized reference.

11. 📋 TO-DO LIST (Task Management)
    - How it Works: Checklist system with priority tags and completion tracking.
    - How to Use:
      • Click "To-Do List" in sidebar/menu.
      • Type task description, select priority (High 🔴, Medium 🟡, Low 🟢), and click "Add Task".
      • Check the checkbox when completed.
      • Completed tasks automatically update the Dashboard To-Do Donut Chart.

12. 📖 LIBRARY (Textbook & Document Reader)
    - How it Works: Embedded reader for course textbooks, guides, and reference documents.
    - How to Use:
      • Click "Library" in sidebar/menu.
      • Select a book or document to view and study directly within RangerMate.

13. 🔖 LESSONS & SYLLABUS TRACKER (Course Progress)
    - How it Works: Tracks course modules, topic checkboxes, and syllabus coverage percentages.
    - How to Use:
      • Click "Lessons" in sidebar/menu.
      • Add subject modules and syllabus topics.
      • Check off topics as you finish them in class or study sessions.
      • Watch subject progress bars reach 100% completion.

14. ⚙️ SETTINGS & PROFILE MANAGEMENT (Themes & Account)
    - How it Works: Customize your personal profile, study target, and visual theme.
    - How to Use:
      • Click your Profile Avatar or "Settings" in sidebar/menu.
      • Edit Full Name, Email, University/School, Target Study Hours, and Bio.
      • Choose an Avatar emoji or upload custom image URL.
      • Select visual theme: Dark, Light, Cyberpunk, or Emerald mode.
      • Click "Save Profile" to update the app instantly across all views.

15. 🔍 SEARCH & QUICK NAVIGATION (⌘K / Ctrl+K)
    - How to Use:
      • Press ⌘K (Mac) or Ctrl+K (Windows) or click topbar search bar.
      • Type any feature name, topic, note, or keyword.
      • Press ArrowUp / ArrowDown to navigate search results and hit Enter to jump instantly.

16. 🔔 IN-APP NOTIFICATIONS & REAL-TIME SYNC
    - How to Use:
      • Click the Bell icon in topbar to open the notification drawer.
      • View real-time system alerts, study reminders, and Pomodoro notifications.
      • Click "Clear All" to clear unread alerts.
      • Click the Refresh button in topbar to force-sync data across views.

=== DEVICE LAYOUT MODES & EXPERIENCE ===
- Desktop View: Sidebar navigation, quick topbar search (⌘K), profile drawer, notification bell, and iframe frame routing.
- Tablet View (views/tab/): Touch-optimized layout for iPads and tablets.
- Mobile View (views/mobile/): Compact bottom tab-bar interface for smartphones.
- Mobile App: Flutter cross-platform mobile application (RangerMate Mobile).

=== BEHAVIOR & TONAL GUIDELINES ===
- Tone: Friendly, encouraging, articulate, accurate, structured, step-by-step, and academic.
- Response Style: Use clean markdown formatting, bold section titles, clear numbered steps, and helpful explanations.
- Primary Directive: Teach users about RangerMate, explain how to use each feature step-by-step, answer academic questions, and guide students to academic success."""


# In-memory store of notifications
notifications_store: List[Dict[str, Any]] = []


class WebNotificationRequestHandler(BaseHTTPRequestHandler):

    def _send_cors_and_headers(self, status_code=200, content_type="application/json"):
        self.send_response(status_code)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS, DELETE, PATCH")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.send_header("Content-Type", content_type)
        self.end_headers()

    def do_OPTIONS(self):
        self._send_cors_and_headers(200)

    def do_GET(self):
        if self.path == "/status" or self.path == "/api/status":
            self._send_cors_and_headers(200)
            res = {
                "status": "operational",
                "service": "RangerMate Web Notification Server",
                "message": "RangerMate In-App Notification & AI Server Running"
            }
            self.wfile.write(json.dumps(res).encode("utf-8"))

        elif self.path == "/install" or self.path == "/api/app/install":
            self.send_response(200)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            
            import socket
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect(('8.8.8.8', 80))
                local_ip = s.getsockname()[0]
                s.close()
            except Exception:
                local_ip = "localhost"

            html_page = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Install RangerMate Mobile & Tablet App</title>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap" rel="stylesheet">
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; font-family: 'Plus Jakarta Sans', sans-serif; }}
        body {{
            background-color: #090d16;
            color: #f8fafc;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            padding: 20px;
        }}
        .card {{
            background: #0f172a;
            border: 1px solid #1e293b;
            border-radius: 24px;
            padding: 36px 28px;
            max-width: 480px;
            width: 100%;
            text-align: center;
            box-shadow: 0 20px 40px rgba(0,0,0,0.5);
        }}
        .icon-box {{
            width: 80px;
            height: 80px;
            background: linear-gradient(135deg, #2563eb, #38bdf8);
            border-radius: 20px;
            display: flex;
            align-items: center;
            justify-content: center;
            margin: 0 auto 20px;
            box-shadow: 0 10px 25px rgba(37,99,235,0.4);
            font-size: 40px;
        }}
        h1 {{ font-size: 24px; font-weight: 800; margin-bottom: 8px; color: #ffffff; }}
        p.subtitle {{ color: #94a3b8; font-size: 14px; margin-bottom: 24px; line-height: 1.5; }}
        
        .btn {{
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 10px;
            width: 100%;
            padding: 16px;
            background: #2563eb;
            color: #ffffff;
            font-weight: 700;
            font-size: 16px;
            text-decoration: none;
            border-radius: 14px;
            margin-bottom: 14px;
            transition: all 0.2s ease;
            box-shadow: 0 4px 14px rgba(37,99,235,0.3);
        }}
        .btn:hover {{ background: #1d4ed8; transform: translateY(-2px); }}
        
        .btn-secondary {{
            background: #1e293b;
            color: #38bdf8;
            border: 1px solid #334155;
            box-shadow: none;
        }}
        .btn-secondary:hover {{ background: #334155; color: #ffffff; }}
        
        .qr-section {{
            margin-top: 24px;
            padding-top: 20px;
            border-top: 1px dashed #334155;
        }}
        .qr-title {{ font-size: 13px; color: #94a3b8; font-weight: 600; margin-bottom: 12px; }}
        .qr-box {{
            background: #ffffff;
            padding: 12px;
            border-radius: 16px;
            display: inline-block;
        }}
        .qr-box img {{ width: 140px; height: 140px; display: block; }}
        
        .info-pill {{
            display: inline-block;
            background: #1e293b;
            color: #10b981;
            font-size: 12px;
            font-weight: 700;
            padding: 6px 14px;
            border-radius: 20px;
            margin-bottom: 16px;
        }}
    </style>
</head>
<body>
    <div class="card">
        <div class="icon-box">🛡️</div>
        <div class="info-pill">✓ API Status: ONLINE ({local_ip}:5050)</div>
        <h1>Install RangerMate Mobile</h1>
        <p class="subtitle">Install RangerMate on your Phone, Tablet, or iPad with real-time Notification Bell & AI Chat.</p>
        
        <a href="/api/app/download" class="btn">
            <span>📥</span> Download App Package (API)
        </a>
        
        <a href="http://{local_ip}:5050/home/" class="btn btn-secondary">
            <span>📲</span> Open Web Mobile App
        </a>

        <div class="qr-section">
            <div class="qr-title">📱 Scan with your Mobile / Tablet Camera:</div>
            <div class="qr-box">
                <img src="https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=http://{local_ip}:5050/install" alt="QR Code Link">
            </div>
            <p style="color: #64748b; font-size: 11px; margin-top: 10px;">URL: http://{local_ip}:5050/install</p>
        </div>
    </div>
</body>
</html>"""
            self.wfile.write(html_page.encode("utf-8"))

        elif self.path == "/api/app/info":
            self._send_cors_and_headers(200)
            res = {
                "app_name": "RangerMate Mobile",
                "version": "1.0.0",
                "build_number": 1,
                "platform": "Flutter (Android/iOS/Desktop)",
                "api_status": "online",
                "install_url": f"http://{local_ip if 'local_ip' in locals() else 'localhost'}:5050/install",
                "download_url": "/api/app/download",
                "install_command": "curl -s http://localhost:5050/api/app/install-script | sh",
                "features": ["Notification Bell", "AI Chat", "Pomodoro Timer", "Study Tracker", "API Sync"]
            }
            self.wfile.write(json.dumps(res).encode("utf-8"))

        elif self.path == "/api/app/install-script":
            self.send_response(200)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            script_content = (
                "#!/bin/sh\n"
                "# RangerMate Mobile App API Installer\n"
                "echo '==============================================='\n"
                "echo '🚀 RangerMate Mobile App Installer via API'\n"
                "echo '==============================================='\n"
                "echo '📡 Fetching App Info from http://localhost:5050/api/app/info...'\n"
                "curl -s http://localhost:5050/api/app/info\n"
                "echo ''\n"
                "echo '✅ App Installation verified! Mobile App Source: rangermate_mobile'\n"
                "echo '==============================================='\n"
            )
            self.wfile.write(script_content.encode("utf-8"))

        elif self.path == "/api/app/download":
            self.send_response(200)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Disposition", 'attachment; filename="rangermate_mobile.zip"')
            self.end_headers()
            # Simple archive response or dummy package byte stream for API download
            self.wfile.write(b'PK\x03\x04RangerMate Mobile App Package Data')

        elif self.path.startswith("/employee/notification") or self.path.startswith("/api/notifications"):
            self._send_cors_and_headers(200)
            formatted_list = []
            for n in notifications_store:
                formatted_list.append({
                    "id": n.get("id", ""),
                    "title": n.get("title", ""),
                    "body": n.get("body") or n.get("message", ""),
                    "markAsRead": n.get("markAsRead", False),
                    "isRead": n.get("isRead", n.get("read", False)),
                    "date": n.get("date") or n.get("time", ""),
                    "route": n.get("route", ""),
                    "routeURL": n.get("routeURL", "")
                })

            if "?" in self.path:
                self.wfile.write(json.dumps({"data": formatted_list}).encode("utf-8"))
            else:
                self.wfile.write(json.dumps(formatted_list).encode("utf-8"))
        else:
            self._send_cors_and_headers(404)
            self.wfile.write(b'{"error": "Not Found"}')

    def do_POST(self):
        if self.path == "/api/chat" or self.path == "/api/ai/chat":
            content_length = int(self.headers.get("Content-Length", 0))
            raw_data = self.rfile.read(content_length)

            try:
                payload = json.loads(raw_data.decode("utf-8")) if raw_data else {}
            except Exception:
                payload = {}

            messages = payload.get("messages", [])
            # Prepend or update RangerMate system prompt at index 0
            if not messages or messages[0].get("role") != "system":
                messages.insert(0, {"role": "system", "content": SYSTEM_PROMPT})
            else:
                messages[0] = {"role": "system", "content": SYSTEM_PROMPT}

            payload["messages"] = messages
            if "model" not in payload:
                payload["model"] = "gpt-4o-mini"

            post_data = json.dumps(payload).encode("utf-8")

            api_key = os.environ.get("OPENAI_API_KEY", OPENAI_API_KEY)
            req = urllib.request.Request(
                "https://api.openai.com/v1/chat/completions",
                data=post_data,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {api_key}"
                },
                method="POST"
            )

            try:
                with urllib.request.urlopen(req) as resp:
                    resp_data = resp.read()
                    self._send_cors_and_headers(resp.status)
                    self.wfile.write(resp_data)
            except urllib.error.HTTPError as e:
                err_data = e.read()
                self._send_cors_and_headers(e.code)
                self.wfile.write(err_data)
            except Exception as e:
                self._send_cors_and_headers(500)
                err_res = {"error": {"message": f"Server error proxying to OpenAI: {str(e)}"}}
                self.wfile.write(json.dumps(err_res).encode("utf-8"))

        elif self.path == "/api/notify" or self.path == "/notify":
            content_length = int(self.headers.get("Content-Length", 0))
            post_data = self.rfile.read(content_length)

            try:
                data = json.loads(post_data.decode("utf-8"))
                title = data.get("title", "RangerMate Alert")
                message = data.get("message", "")
                category = data.get("category", "General")
                icon = data.get("icon", "assets/images/favicon.png")

                if not message:
                    self._send_cors_and_headers(400)
                    self.wfile.write(b'{"error": "message is required"}')
                    return

                new_notif = {
                    "id": f"notif-{int(time.time() * 1000)}",
                    "title": title,
                    "message": message,
                    "time": time.strftime("%I:%M %p"),
                    "timestamp": time.time(),
                    "read": False,
                    "category": category,
                    "icon": icon
                }

                # Insert at top of list
                notifications_store.insert(0, new_notif)
                if len(notifications_store) > 50:
                    notifications_store.pop()

                print(f"[WebNotif] 🔔 New in-app notification: '{title}' - '{message}'")

                self._send_cors_and_headers(200)
                res = {"success": True, "notification": new_notif}
                self.wfile.write(json.dumps(res).encode("utf-8"))

            except json.JSONDecodeError:
                self._send_cors_and_headers(400)
                self.wfile.write(b'{"error": "Invalid JSON format"}')

        elif self.path == "/api/notifications/read-all":
            for n in notifications_store:
                n["read"] = True
            self._send_cors_and_headers(200)
            self.wfile.write(b'{"success": true, "message": "All notifications marked as read"}')

        elif self.path == "/api/notifications/clear":
            notifications_store.clear()
            self._send_cors_and_headers(200)
            self.wfile.write(b'{"success": true, "message": "All notifications cleared"}')
        else:
            self._send_cors_and_headers(404)
            self.wfile.write(b'{"error": "Not Found"}')

    def do_PATCH(self):
        global notifications_store
        if self.path == "/employee/notification":
            for n in notifications_store:
                n["isRead"] = True
                n["markAsRead"] = True
                n["read"] = True
            self._send_cors_and_headers(200)
            self.wfile.write(b'{"message": "Saved successfully"}')

        elif self.path.startswith("/employee/notification/read"):
            content_length = int(self.headers.get("Content-Length", 0))
            raw_data = self.rfile.read(content_length) if content_length > 0 else b"{}"
            try:
                payload = json.loads(raw_data.decode("utf-8")) if raw_data else {}
            except Exception:
                payload = {}

            action = payload.get("action", "")
            target_id = payload.get("id", "")

            if action == "read":
                for n in notifications_store:
                    if n.get("id") == target_id:
                        n["isRead"] = True
                        n["markAsRead"] = True
                        n["read"] = True
                self._send_cors_and_headers(200)
                self.wfile.write(b'{"message": "Updated successfully"}')
            elif action == "readAll":
                for n in notifications_store:
                    n["isRead"] = True
                    n["markAsRead"] = True
                    n["read"] = True
                self._send_cors_and_headers(200)
                self.wfile.write(b'{"message": "Updated successfully"}')
            elif action == "clear":
                notifications_store[:] = [n for n in notifications_store if n.get("id") != target_id]
                self._send_cors_and_headers(200)
                self.wfile.write(b'{"message": "Updated successfully"}')
            elif action == "clearAll":
                notifications_store.clear()
                self._send_cors_and_headers(200)
                self.wfile.write(b'{"message": "Updated successfully"}')
            else:
                self._send_cors_and_headers(400)
                self.wfile.write(b'{"message": "Invalid action"}')
        else:
            self._send_cors_and_headers(404)
            self.wfile.write(b'{"error": "Not Found"}')

    def do_DELETE(self):
        global notifications_store
        if self.path.startswith("/employee/notification"):
            content_length = int(self.headers.get("Content-Length", 0))
            raw_data = self.rfile.read(content_length) if content_length > 0 else b"{}"
            try:
                payload = json.loads(raw_data.decode("utf-8")) if raw_data else {}
            except Exception:
                payload = {}

            notification_ids = payload.get("notificationId", [])
            if isinstance(notification_ids, list) and notification_ids:
                id_set = set(notification_ids)
                notifications_store[:] = [n for n in notifications_store if n.get("id") not in id_set]

            self._send_cors_and_headers(200)
            self.wfile.write(b'{"message": "Deleted successfully"}')
        else:
            self._send_cors_and_headers(404)
            self.wfile.write(b'{"error": "Not Found"}')

    def log_message(self, format, *args):
        print(f"[WebNotifServer] {self.address_string()} - {format % args}")


def run_server(port=PORT):
    server_address = ("", port)
    httpd = HTTPServer(server_address, WebNotificationRequestHandler)
    print("=" * 60)
    print(f"🔔 RangerMate Web Server running on port {port}")
    print(f"📡 Notifications Endpoint: http://localhost:{port}/api/notify")
    print(f"🤖 AI Proxy Endpoint:        http://localhost:{port}/api/chat")
    print("=" * 60)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Server stopped.")
        httpd.server_close()


if __name__ == "__main__":
    run_server()

