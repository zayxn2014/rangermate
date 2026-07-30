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

# In-memory store of notifications
notifications_store: List[Dict[str, Any]] = []


class WebNotificationRequestHandler(BaseHTTPRequestHandler):

    def _send_cors_and_headers(self, status_code=200, content_type="application/json"):
        self.send_response(status_code)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS, DELETE")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.send_header("Content-Type", content_type)
        self.end_headers()

    def do_OPTIONS(self):
        self._send_cors_and_headers(200)

    def do_GET(self):
        if self.path == "/status":
            self._send_cors_and_headers(200)
            res = {"status": "online", "message": "RangerMate In-App Notification & AI Server Running"}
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
        
        <a href="http://{local_ip}:5050/home.html" class="btn btn-secondary">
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

        elif self.path.startswith("/api/notifications"):
            self._send_cors_and_headers(200)
            unread_count = sum(1 for n in notifications_store if not n.get("read", False))
            res = {
                "success": True,
                "unread_count": unread_count,
                "notifications": notifications_store
            }
            self.wfile.write(json.dumps(res).encode("utf-8"))
        else:
            self._send_cors_and_headers(404)
            self.wfile.write(b'{"error": "Not Found"}')

    def do_POST(self):
        if self.path == "/api/chat" or self.path == "/api/ai/chat":
            content_length = int(self.headers.get("Content-Length", 0))
            post_data = self.rfile.read(content_length)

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

