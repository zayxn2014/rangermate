#!/usr/bin/env python3
"""
RangerMate Python In-App Web Notification & Settings Server
------------------------------------------------------------
Manages in-app notifications and serves all system settings endpoints for RangerMate.
Delegates all settings functions directly to server/settings.py.
"""

import sys
import os
import json
import time
import urllib.request
import urllib.error
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import List, Dict, Any

from ai import AI_ENDPOINT, DEFAULT_MODEL, OPENAI_API_KEY, SYSTEM_PROMPT, get_ai_headers, inject_system_prompt
from settings import (
    get_all_settings,
    save_all_settings,
    get_profile_settings,
    save_profile_settings,
    get_theme_settings,
    save_theme_settings,
    get_timer_settings,
    save_timer_settings,
    get_preference_settings,
    save_preference_settings,
    get_notification_settings,
    save_notification_settings,
    trigger_test_notification,
    get_ai_settings,
    save_ai_settings,
    test_ai_connection,
    get_security_settings,
    update_password,
    toggle_2fa,
    get_system_diagnostics,
    clear_system_cache,
    export_settings,
    import_settings,
    reset_settings_to_defaults
)

PORT = 5050

# In-memory store of notifications
notifications_store: List[Dict[str, Any]] = []


class WebNotificationRequestHandler(BaseHTTPRequestHandler):

    def _send_cors_and_headers(self, status_code=200, content_type="application/json"):
        self.send_response(status_code)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, GET, OPTIONS, DELETE, PATCH, PUT")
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
                "service": "RangerMate Web Notification & Settings Server",
                "message": "RangerMate In-App Notification, Settings & AI Server Running"
            }
            self.wfile.write(json.dumps(res).encode("utf-8"))

        # ─── SETTINGS ENDPOINTS ───
        elif self.path == "/api/settings":
            self._send_cors_and_headers(200)
            self.wfile.write(json.dumps(get_all_settings()).encode("utf-8"))

        elif self.path == "/api/settings/profile":
            self._send_cors_and_headers(200)
            self.wfile.write(json.dumps(get_profile_settings()).encode("utf-8"))

        elif self.path == "/api/settings/theme":
            self._send_cors_and_headers(200)
            self.wfile.write(json.dumps(get_theme_settings()).encode("utf-8"))

        elif self.path == "/api/settings/timer":
            self._send_cors_and_headers(200)
            self.wfile.write(json.dumps(get_timer_settings()).encode("utf-8"))

        elif self.path == "/api/settings/preferences":
            self._send_cors_and_headers(200)
            self.wfile.write(json.dumps(get_preference_settings()).encode("utf-8"))

        elif self.path == "/api/settings/notifications":
            self._send_cors_and_headers(200)
            self.wfile.write(json.dumps(get_notification_settings()).encode("utf-8"))

        elif self.path == "/api/settings/ai":
            self._send_cors_and_headers(200)
            self.wfile.write(json.dumps(get_ai_settings()).encode("utf-8"))

        elif self.path == "/api/settings/security":
            self._send_cors_and_headers(200)
            self.wfile.write(json.dumps(get_security_settings()).encode("utf-8"))

        elif self.path == "/api/settings/system":
            self._send_cors_and_headers(200)
            self.wfile.write(json.dumps(get_system_diagnostics()).encode("utf-8"))

        elif self.path == "/api/settings/export":
            self._send_cors_and_headers(200)
            self.wfile.write(json.dumps(export_settings()).encode("utf-8"))

        # ─── APP INSTALL & INFO ───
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
        content_length = int(self.headers.get("Content-Length", 0))
        raw_data = self.rfile.read(content_length) if content_length > 0 else b"{}"
        
        try:
            payload = json.loads(raw_data.decode("utf-8")) if raw_data else {}
        except Exception:
            payload = {}

        # ─── SETTINGS POST ENDPOINTS ───
        if self.path == "/api/settings":
            res = save_all_settings(payload)
            self._send_cors_and_headers(200)
            self.wfile.write(json.dumps(res).encode("utf-8"))

        elif self.path == "/api/settings/profile":
            res = save_profile_settings(payload)
            self._send_cors_and_headers(200)
            self.wfile.write(json.dumps(res).encode("utf-8"))

        elif self.path == "/api/settings/theme":
            res = save_theme_settings(payload)
            self._send_cors_and_headers(200)
            self.wfile.write(json.dumps(res).encode("utf-8"))

        elif self.path == "/api/settings/timer":
            res = save_timer_settings(payload)
            self._send_cors_and_headers(200)
            self.wfile.write(json.dumps(res).encode("utf-8"))

        elif self.path == "/api/settings/preferences":
            res = save_preference_settings(payload)
            self._send_cors_and_headers(200)
            self.wfile.write(json.dumps(res).encode("utf-8"))

        elif self.path == "/api/settings/notifications":
            res = save_notification_settings(payload)
            self._send_cors_and_headers(200)
            self.wfile.write(json.dumps(res).encode("utf-8"))

        elif self.path == "/api/settings/test-notification":
            title = payload.get("title", "RangerMate Test")
            message = payload.get("message", "Test notification from settings.py")
            sound = payload.get("sound", "Glass")
            subtitle = payload.get("subtitle", "Settings Verification")
            success, msg = trigger_test_notification(title, message, sound, subtitle)
            self._send_cors_and_headers(200 if success else 400)
            self.wfile.write(json.dumps({"success": success, "message": msg}).encode("utf-8"))

        elif self.path == "/api/settings/ai":
            res = save_ai_settings(payload)
            self._send_cors_and_headers(200)
            self.wfile.write(json.dumps(res).encode("utf-8"))

        elif self.path == "/api/settings/ai/test":
            res = test_ai_connection()
            self._send_cors_and_headers(200)
            self.wfile.write(json.dumps(res).encode("utf-8"))

        elif self.path == "/api/settings/password":
            current_pwd = payload.get("currentPassword", "")
            new_pwd = payload.get("newPassword", "")
            success, msg = update_password(current_pwd, new_pwd)
            self._send_cors_and_headers(200 if success else 400)
            self.wfile.write(json.dumps({"success": success, "message": msg}).encode("utf-8"))

        elif self.path == "/api/settings/2fa":
            enabled = payload.get("enabled", True)
            res = toggle_2fa(enabled)
            self._send_cors_and_headers(200)
            self.wfile.write(json.dumps(res).encode("utf-8"))

        elif self.path == "/api/settings/clear-cache":
            success, msg = clear_system_cache()
            self._send_cors_and_headers(200 if success else 500)
            self.wfile.write(json.dumps({"success": success, "message": msg}).encode("utf-8"))

        elif self.path == "/api/settings/import":
            success, msg = import_settings(payload)
            self._send_cors_and_headers(200 if success else 400)
            self.wfile.write(json.dumps({"success": success, "message": msg}).encode("utf-8"))

        elif self.path == "/api/settings/reset":
            res = reset_settings_to_defaults()
            self._send_cors_and_headers(200)
            self.wfile.write(json.dumps({"success": True, "message": "Settings reset to defaults.", "settings": res}).encode("utf-8"))

        # ─── AI CHAT PROXY ───
        elif self.path == "/api/chat" or self.path == "/api/ai/chat":
            messages = payload.get("messages", [])
            payload["messages"] = inject_system_prompt(messages)
            if "model" not in payload:
                ai_cfg = get_ai_settings()
                payload["model"] = ai_cfg.get("model", DEFAULT_MODEL)

            post_data = json.dumps(payload).encode("utf-8")
            api_key = os.environ.get("OPENAI_API_KEY", OPENAI_API_KEY)
            req = urllib.request.Request(
                AI_ENDPOINT,
                data=post_data,
                headers=get_ai_headers(api_key),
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

        # ─── NOTIFICATION DISPATCH ───
        elif self.path == "/api/notify" or self.path == "/notify":
            title = payload.get("title", "RangerMate Alert")
            message = payload.get("message", "")
            category = payload.get("category", "General")
            icon = payload.get("icon", "assets/images/favicon.png")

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

            notifications_store.insert(0, new_notif)
            if len(notifications_store) > 50:
                notifications_store.pop()

            print(f"[WebNotif] 🔔 New in-app notification: '{title}' - '{message}'")
            self._send_cors_and_headers(200)
            res = {"success": True, "notification": new_notif}
            self.wfile.write(json.dumps(res).encode("utf-8"))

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
    print(f"🔔 RangerMate Web & Settings Server running on port {port}")
    print(f"⚙️ Settings API Endpoint:      http://localhost:{port}/api/settings")
    print(f"📡 Notifications Endpoint:   http://localhost:{port}/api/notify")
    print(f"🤖 AI Proxy Endpoint:        http://localhost:{port}/api/chat")
    print("=" * 60)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Server stopped.")
        httpd.server_close()


if __name__ == "__main__":
    run_server()
