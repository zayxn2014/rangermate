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

