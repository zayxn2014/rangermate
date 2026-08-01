#!/usr/bin/env python3
"""
Unit Test Suite for ValarHR Task API Integration (api.valarhr.com/task/)
-------------------------------------------------------------------------
Tests POST, PATCH, GET, GET by taskId, and DELETE /task endpoints with token auth.
"""

import json
import time
import unittest
import urllib.request
import urllib.error
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler

TEST_PORT = 5059
TASK_API_URL = f"http://127.0.0.1:{TEST_PORT}/task"

# In-memory store for mock Task server
mock_task_store = {}


class MockValarHRTaskHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass  # Suppress default HTTP server logs during unit tests

    def _send_json(self, status_code, data):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization, token")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PATCH, DELETE, OPTIONS")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization, token")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PATCH, DELETE, OPTIONS")
        self.end_headers()

    def do_GET(self):
        token_header = self.headers.get("token", "")
        if not token_header:
            self._send_json(401, {"message": "Unauthorized - Missing token"})
            return

        if "?" in self.path:
            query = self.path.split("?", 1)[1]
            params = dict(p.split("=", 1) for p in query.split("&") if "=" in p)
            if "taskId" in params:
                task_id = params["taskId"]
                task = next((t for t in mock_task_store.values() if t.get("taskId") == task_id or t.get("_id") == task_id), None)
                if task and not task.get("isDeleted", False):
                    self._send_json(200, {"task": task})
                else:
                    self._send_json(404, {"message": "Task not found for this taskId"})
                return

        # List all active non-deleted tasks
        active_tasks = [t for t in mock_task_store.values() if not t.get("isDeleted", False)]
        self._send_json(200, active_tasks)

    def do_POST(self):
        token_header = self.headers.get("token", "")
        if not token_header:
            self._send_json(401, {"message": "Unauthorized - Missing token"})
            return

        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length).decode("utf-8") if content_length > 0 else "{}"
        payload = json.loads(body)

        _id = f"64f8a1b2c3d4e5f6a7b8c{len(mock_task_store) + 10:03d}"
        task_id = f"TASK{len(mock_task_store) + 1:05d}"

        new_task = {
          "_id": _id,
          "companyId": "COMP001",
          "taskId": task_id,
          "title": payload.get("title", "Untitled Task"),
          "description": payload.get("description", ""),
          "type": payload.get("type", "Standalone"),
          "status": payload.get("status", "Pending"),
          "priority": payload.get("priority", "High"),
          "dueDate": payload.get("dueDate", "2026-08-15T00:00:00.000Z"),
          "assignedToId": payload.get("assignedToId", "EMP001"),
          "assignees": payload.get("assignees", []),
          "app": payload.get("app", "ProjectManagement"),
          "estimatedTime": payload.get("estimatedTime", "1 hour"),
          "isDeleted": False,
          "createdAt": "2026-07-31T10:30:00.000Z",
          "updatedAt": "2026-07-31T10:30:00.000Z"
        }

        mock_task_store[_id] = new_task
        self._send_json(201, {
            "message": "Task created successfully",
            "data": new_task
        })

    def do_PATCH(self):
        token_header = self.headers.get("token", "")
        if not token_header:
            self._send_json(401, {"message": "Unauthorized - Missing token"})
            return

        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length).decode("utf-8") if content_length > 0 else "{}"
        payload = json.loads(body)

        _id = payload.get("_id")
        task_id = payload.get("taskId")
        task = next((t for t in mock_task_store.values() if t.get("_id") == _id or t.get("taskId") == task_id), None)

        if not task or task.get("isDeleted", False):
            self._send_json(404, {"message": "Task not found for update"})
            return

        task.update(payload)
        task["updatedAt"] = "2026-07-31T11:00:00.000Z"
        self._send_json(200, {
            "message": "Task saved successfully",
            "data": task
        })

    def do_DELETE(self):
        token_header = self.headers.get("token", "")
        if not token_header:
            self._send_json(401, {"message": "Unauthorized - Missing token"})
            return

        if "?" not in self.path:
            self._send_json(400, {"message": "TaskId is required for deletion"})
            return

        query = self.path.split("?", 1)[1]
        params = dict(p.split("=", 1) for p in query.split("&") if "=" in p)
        task_id = params.get("taskId")

        if not task_id:
            self._send_json(400, {"message": "TaskId is required for deletion"})
            return

        task = next((t for t in mock_task_store.values() if t.get("taskId") == task_id or t.get("_id") == task_id), None)
        if not task or task.get("isDeleted", False):
            self._send_json(404, {"message": "Task not found for deletion"})
            return

        task["isDeleted"] = True
        self._send_json(200, {"message": "Task deleted successfully"})


class TestValarHRTaskAPI(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        mock_task_store.clear()
        cls.server = HTTPServer(("127.0.0.1", TEST_PORT), MockValarHRTaskHandler)
        cls.server_thread = threading.Thread(target=cls.server.serve_forever)
        cls.server_thread.daemon = True
        cls.server_thread.start()
        time.sleep(0.3)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def _request(self, endpoint, method="GET", data=None, token="mock_jwt_token_123"):
        url = f"{TASK_API_URL}{endpoint}"
        headers = {
            "Content-Type": "application/json"
        }
        if token:
            headers["token"] = token

        req_data = None
        if data is not None:
            req_data = json.dumps(data).encode("utf-8")
            headers["Content-Length"] = str(len(req_data))

        req = urllib.request.Request(url, data=req_data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req) as resp:
                body = resp.read().decode("utf-8")
                return resp.status, resp.headers, body
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8")
            return e.code, e.headers, body

    def test_01_create_task_post(self):
        """POST /task creates a new task and returns 201 Created."""
        payload = {
            "title": "Complete Project Documentation",
            "description": "Write comprehensive documentation for the project",
            "type": "Standalone",
            "status": "Pending",
            "priority": "High",
            "dueDate": "2026-08-15T00:00:00.000Z",
            "assignedToId": "EMP001",
            "assignees": [
                {
                    "employeeId": "EMP001",
                    "role": "Owner",
                    "status": "Pending",
                    "dueDate": "2026-08-15T00:00:00.000Z"
                }
            ],
            "app": "ProjectManagement",
            "estimatedTime": "8 hours"
        }
        status, _, body = self._request("/", method="POST", data=payload)
        self.assertEqual(status, 201)
        res = json.loads(body)
        self.assertEqual(res.get("message"), "Task created successfully")
        self.assertIn("data", res)
        self.assertEqual(res["data"]["title"], "Complete Project Documentation")
        self.assertEqual(res["data"]["taskId"], "TASK00001")

    def test_02_get_all_tasks(self):
        """GET /task returns active tasks list."""
        status, _, body = self._request("/", method="GET")
        self.assertEqual(status, 200)
        tasks = json.loads(body)
        self.assertIsInstance(tasks, list)
        self.assertGreaterEqual(len(tasks), 1)

    def test_03_get_single_task_by_id(self):
        """GET /task?taskId=TASK00001 returns single task object."""
        status, _, body = self._request("/?taskId=TASK00001", method="GET")
        self.assertEqual(status, 200)
        res = json.loads(body)
        self.assertIn("task", res)
        self.assertEqual(res["task"]["taskId"], "TASK00001")

    def test_04_patch_update_task(self):
        """PATCH /task updates existing task status and title."""
        payload = {
            "taskId": "TASK00001",
            "title": "Complete Project Documentation - Updated",
            "status": "In Progress",
            "completionNotes": "Started working on documentation"
        }
        status, _, body = self._request("/", method="PATCH", data=payload)
        self.assertEqual(status, 200)
        res = json.loads(body)
        self.assertEqual(res.get("message"), "Task saved successfully")
        self.assertEqual(res["data"]["status"], "In Progress")

    def test_05_delete_task_soft_delete(self):
        """DELETE /task?taskId=TASK00001 performs soft deletion."""
        status, _, body = self._request("/?taskId=TASK00001", method="DELETE")
        self.assertEqual(status, 200)
        res = json.loads(body)
        self.assertEqual(res.get("message"), "Task deleted successfully")

        # Verify task is no longer in GET /task list
        status, _, body = self._request("/", method="GET")
        tasks = json.loads(body)
        self.assertFalse(any(t["taskId"] == "TASK00001" for t in tasks))

    def test_06_unauthorized_access_fails(self):
        """Request without Authorization token returns 401 Unauthorized."""
        status, _, body = self._request("/", method="GET", token="")
        self.assertEqual(status, 401)
        res = json.loads(body)
        self.assertEqual(res.get("message"), "Unauthorized - Missing token")


if __name__ == "__main__":
    unittest.main()
