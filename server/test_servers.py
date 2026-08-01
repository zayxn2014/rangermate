#!/usr/bin/env python3
"""
RangerMate Comprehensive Unit Test Suite
----------------------------------------
Tests for RangerMate Python Server Endpoints, Notification Store,
CORS headers, AI system prompt injection, Notifier Helpers, App Installer,
Pomodoro Notifier, Task Reminder, and CSS/Theme validation.
"""

import os
import sys
import json
import time
import unittest
import threading
import urllib.request
import urllib.error
from unittest.mock import patch
from http.server import HTTPServer

# Add server directory to path
sys.path.insert(0, os.path.dirname(__file__))

import notifier
from web_notif_server import WebNotificationRequestHandler, notifications_store, SYSTEM_PROMPT
from install_app_api import install_via_api
from pomodoro_notifier import run_pomodoro
from task_reminder import add_scheduled_reminder

TEST_PORT = 5058
BASE_URL = f"http://127.0.0.1:{TEST_PORT}"


class TestServerBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Start the WebNotificationRequestHandler HTTP Server on a test port."""
        cls.server = HTTPServer(("127.0.0.1", TEST_PORT), WebNotificationRequestHandler)
        cls.server_thread = threading.Thread(target=cls.server.serve_forever)
        cls.server_thread.daemon = True
        cls.server_thread.start()
        time.sleep(0.3)

    @classmethod
    def tearDownClass(cls):
        """Shutdown the test HTTP server."""
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        """Reset the in-memory notifications store before each test."""
        notifications_store.clear()

    def _make_request(self, path, method="GET", data=None, headers=None):
        if headers is None:
            headers = {}
        url = f"{BASE_URL}{path}"
        req_data = None
        if data is not None:
            if isinstance(data, (dict, list)):
                req_data = json.dumps(data).encode("utf-8")
                headers["Content-Type"] = "application/json"
            elif isinstance(data, bytes):
                req_data = data
            headers["Content-Length"] = str(len(req_data))

        req = urllib.request.Request(url, data=req_data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req) as response:
                body = response.read().decode("utf-8")
                return response.status, response.headers, body
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8")
            return e.code, e.headers, body


class TestNotificationServerEndpoints(TestServerBase):

    def test_01_status_endpoint(self):
        """GET /api/status should return 200 OK and server status JSON."""
        status, headers, body = self._make_request("/api/status")
        self.assertEqual(status, 200)
        data = json.loads(body)
        self.assertEqual(data.get("status"), "operational")
        self.assertEqual(data.get("service"), "RangerMate Web Notification Server")
        self.assertIn("Access-Control-Allow-Origin", headers)

    def test_02_options_cors(self):
        """OPTIONS request to any endpoint should return 200 OK with CORS headers."""
        status, headers, body = self._make_request("/api/notify", method="OPTIONS")
        self.assertEqual(status, 200)
        self.assertEqual(headers.get("Access-Control-Allow-Origin"), "*")
        self.assertIn("GET", headers.get("Access-Control-Allow-Methods", ""))

    def test_03_create_and_fetch_notification(self):
        """POST /api/notify creates a notification and GET /api/notifications returns it."""
        payload = {
            "title": "Study Session Alert",
            "message": "Time to take a 5-minute break!",
            "category": "Pomodoro"
        }
        status, _, body = self._make_request("/api/notify", method="POST", data=payload)
        self.assertEqual(status, 200)
        res = json.loads(body)
        self.assertTrue(res.get("success"))
        self.assertEqual(res["notification"]["title"], "Study Session Alert")
        self.assertEqual(res["notification"]["message"], "Time to take a 5-minute break!")

        # Fetch via GET
        status_get, _, body_get = self._make_request("/api/notifications")
        self.assertEqual(status_get, 200)
        notifs = json.loads(body_get)
        self.assertIsInstance(notifs, list)
        self.assertEqual(len(notifs), 1)
        self.assertEqual(notifs[0]["title"], "Study Session Alert")

    def test_04_mark_read_all(self):
        """POST /api/notifications/read-all marks all stored notifications as read."""
        # Create 2 notifications
        self._make_request("/api/notify", method="POST", data={"title": "T1", "message": "M1"})
        self._make_request("/api/notify", method="POST", data={"title": "T2", "message": "M2"})

        status, _, body = self._make_request("/api/notifications/read-all", method="POST")
        self.assertEqual(status, 200)

        # Check notification states
        _, _, body_get = self._make_request("/api/notifications")
        notifs = json.loads(body_get)
        for n in notifs:
            self.assertTrue(n.get("isRead"))

    def test_05_clear_notifications(self):
        """POST /api/notifications/clear clears the notification store."""
        self._make_request("/api/notify", method="POST", data={"title": "T1", "message": "M1"})
        self.assertEqual(len(notifications_store), 1)

        status, _, _ = self._make_request("/api/notifications/clear", method="POST")
        self.assertEqual(status, 200)
        self.assertEqual(len(notifications_store), 0)

    def test_06_delete_specific_notification(self):
        """DELETE /employee/notification with payload deletes target ID."""
        self._make_request("/api/notify", method="POST", data={"title": "T1", "message": "M1"})
        target_id = notifications_store[0]["id"]

        status, _, _ = self._make_request(
            "/employee/notification",
            method="DELETE",
            data={"notificationId": [target_id]}
        )
        self.assertEqual(status, 200)
        self.assertEqual(len(notifications_store), 0)

    def test_07_invalid_json_handling(self):
        """POST /api/notify with invalid JSON returns 400 Bad Request."""
        status, _, body = self._make_request("/api/notify", method="POST", data=b"invalid json")
        self.assertEqual(status, 400)
        res = json.loads(body)
        self.assertIn("error", res)

    def test_08_missing_message_field(self):
        """POST /api/notify missing 'message' field returns 400 error."""
        status, _, body = self._make_request("/api/notify", method="POST", data={"title": "No Body"})
        self.assertEqual(status, 400)
        res = json.loads(body)
        self.assertEqual(res.get("error"), "message is required")


class TestAppInstallerAndHelpers(TestServerBase):

    def test_01_app_info_endpoint(self):
        """GET /api/app/info returns app info payload."""
        status, _, body = self._make_request("/api/app/info")
        self.assertEqual(status, 200)
        data = json.loads(body)
        self.assertEqual(data.get("app_name"), "RangerMate Mobile")
        self.assertEqual(data.get("version"), "1.0.0")

    def test_02_app_download_endpoint(self):
        """GET /api/app/download returns binary mobile app package."""
        status, headers, body = self._make_request("/api/app/download")
        self.assertEqual(status, 200)
        self.assertIn("attachment", headers.get("Content-Disposition", ""))

    def test_03_notifier_helper_dispatches_to_server(self):
        """notifier.send_notification sends payload to local test server."""
        with patch.object(notifier, "API_URL", f"{BASE_URL}/api/notify"):
            success = notifier.send_notification(
                message="Physics Exam Prep",
                title="Exam Reminder",
                subtitle="Chapters 1-5",
                category="Study"
            )
            self.assertTrue(success)
            self.assertEqual(len(notifications_store), 1)
            self.assertEqual(notifications_store[0]["title"], "Exam Reminder")

    def test_04_install_via_api(self):
        """install_via_api queries app info and download endpoints successfully."""
        try:
            install_via_api(BASE_URL)
        except SystemExit as e:
            self.fail(f"install_via_api raised SystemExit({e.code}) unexpectedly")

    def test_05_task_reminder(self):
        """add_scheduled_reminder dispatches a notification when delay is 0."""
        with patch.object(notifier, "API_URL", f"{BASE_URL}/api/notify"):
            add_scheduled_reminder(task_name="Revise Organic Chemistry", delay_minutes=0, category="Task")
            self.assertEqual(len(notifications_store), 1)
            self.assertIn("Organic Chemistry", notifications_store[0]["message"])

    def test_06_pomodoro_notifier(self):
        """run_pomodoro runs cycles and triggers focus & break notifications."""
        with patch.object(notifier, "API_URL", f"{BASE_URL}/api/notify"):
            run_pomodoro(work_minutes=0, break_minutes=0, cycles=1)
            self.assertGreaterEqual(len(notifications_store), 2)


class TestThemeAndStaticAssets(unittest.TestCase):

    def test_01_theme_css_file_exists_and_valid(self):
        """Verify theme.css exists and defines Dark Obsidian custom properties."""
        css_path = os.path.join(os.path.dirname(__file__), "..", "assets", "css", "theme.css")
        self.assertTrue(os.path.exists(css_path), f"theme.css not found at {css_path}")

        with open(css_path, "r", encoding="utf-8") as f:
            content = f.read()

        self.assertIn('[data-theme="dark"]', content)
        self.assertIn('--bg-main: #080c16', content)
        self.assertIn('--bg-card: #111726', content)
        self.assertIn('--accent-primary: #6366f1', content)
        self.assertIn('--border-color: #1f273d', content)

    def test_02_html_pages_link_theme_css(self):
        """Verify core HTML entry points link theme.css."""
        root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        pages = [
            os.path.join(root_dir, "home", "index.html"),
            os.path.join(root_dir, "docs", "index.html"),
            os.path.join(root_dir, "dashboard", "index.html"),
            os.path.join(root_dir, "features", "settings.html")
        ]

        for p in pages:
            self.assertTrue(os.path.exists(p), f"HTML page not found: {p}")
            with open(p, "r", encoding="utf-8") as f:
                html_src = f.read()
            self.assertIn("theme.css", html_src, f"{p} does not link theme.css")


if __name__ == "__main__":
    unittest.main()
