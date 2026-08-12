#!/usr/bin/env python3
"""
RangerMate Admin Portal & User Authentication Server
---------------------------------------------------
Pure Python backend server managing separate databases:
  - Admin Users: admin/admin_users_db.py
  - Student Users: admin/users_db.py

Usage:
  python3 admin/server.py
"""

import os
import sys
import json
import datetime
import urllib.parse
import subprocess
from http.server import HTTPServer, SimpleHTTPRequestHandler

PORT = 5060
ADMIN_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(ADMIN_DIR)
LOGIN_DIR = os.path.join(PROJECT_ROOT, "login")

ADMIN_USERS_PY_FILE = os.path.join(ADMIN_DIR, "admin_users_db.py")
STUDENT_USERS_PY_FILE = os.path.join(ADMIN_DIR, "users_db.py")
LIBRARY_PY_FILE = os.path.join(ADMIN_DIR, "library_db.py")

# Add project root to sys.path for Levels module
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

try:
    from Levels.levels import get_leaderboard, calculate_user_level, MAX_XP, MAX_LEVEL
except Exception as _err:
    print(f"[WARN] Could not import Levels.levels: {_err}")
    get_leaderboard = None
    MAX_XP = 15000
    MAX_LEVEL = 15


# --- ADMIN USERS DB HELPERS ---
def load_admin_users():
    default_admins = [
        {
            "username": "admin",
            "name": "Super Admin",
            "password": "adminpassword123",
            "role": "Administrator",
            "createdAt": "2026-08-10T12:00:00.000Z"
        },
        {
            "username": "zayan_admin",
            "name": "Zayan Admin",
            "password": "rangermate123",
            "role": "Administrator",
            "createdAt": "2026-08-10T12:10:00.000Z"
        }
    ]

    if not os.path.exists(ADMIN_USERS_PY_FILE):
        save_admin_users(default_admins)
        return default_admins

    try:
        with open(ADMIN_USERS_PY_FILE, "r", encoding="utf-8") as f:
            code = f.read()
        namespace = {}
        exec(code, namespace)
        users = namespace.get("ADMIN_USERS", [])
        if not isinstance(users, list):
            users = []
        
        # Merge default admins if not present
        existing_usernames = {str(u.get("username", "")).lower() for u in users}
        for da in default_admins:
            if da["username"].lower() not in existing_usernames:
                users.append(da)
        return users
    except Exception as e:
        print(f"[ERROR] Reading admin/admin_users_db.py: {e}")
        return default_admins



def git_auto_sync(file_path=None, action_desc="Update user database"):
    try:
        db_files = [
            "admin/admin_users_db.py",
            "admin/users_db.py",
            "admin/library_db.py",
            "login/users_db.py"
        ]
        for f in db_files:
            abs_f = os.path.join(PROJECT_ROOT, f)
            if os.path.exists(abs_f):
                subprocess.run(["git", "add", f], cwd=PROJECT_ROOT, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        status_out = subprocess.check_output(["git", "status", "--porcelain"], cwd=PROJECT_ROOT, text=True)
        if status_out.strip():
            subprocess.run(["git", "commit", "-m", f"Auto-sync DB: {action_desc}"], cwd=PROJECT_ROOT, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        # Auto-fetch remote origin
        subprocess.run(["git", "fetch", "origin"], cwd=PROJECT_ROOT, capture_output=True)
        branch = subprocess.check_output(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=PROJECT_ROOT, text=True).strip()

        # Push directly to current branch, main branch, and master branch
        res_branch = subprocess.run(["git", "push", "origin", branch], cwd=PROJECT_ROOT, capture_output=True, text=True)
        res_main = subprocess.run(["git", "push", "origin", f"{branch}:main"], cwd=PROJECT_ROOT, capture_output=True, text=True)
        res_master = subprocess.run(["git", "push", "origin", f"{branch}:master"], cwd=PROJECT_ROOT, capture_output=True, text=True)

        if res_main.returncode == 0 or res_master.returncode == 0 or res_branch.returncode == 0:
            print(f"[GIT AUTO-SYNC] Pushed {action_desc} to origin/{branch}, main, and master code!")
        else:
            err = (res_main.stderr or res_master.stderr or res_branch.stderr or "").strip()
            print(f"[GIT AUTO-SYNC NOTE] Saved locally. Remote push note: {err}")
    except Exception as e:
        print(f"[GIT AUTO-SYNC NOTE] Local save completed. Git sync note: {e}")



def save_admin_users(users_data, action_desc="Updated admin database"):
    try:
        py_content = (
            '"""\n'
            'RangerMate Admin Users Database\n'
            '-------------------------------\n'
            'Auto-generated Python database file containing Administrator accounts.\n'
            'When an Admin user is added on the Admin Portal, this Python file is updated directly.\n'
            '"""\n\n'
            f"ADMIN_USERS = {json.dumps(users_data, indent=2)}\n"
        )
        with open(ADMIN_USERS_PY_FILE, "w", encoding="utf-8") as f:
            f.write(py_content)
        git_auto_sync(ADMIN_USERS_PY_FILE, action_desc)
        return True
    except Exception as e:
        print(f"[ERROR] Writing admin/admin_users_db.py: {e}")
        return False


# --- STUDENT USERS DB HELPERS ---
def load_student_users():
    if not os.path.exists(STUDENT_USERS_PY_FILE):
        default_students = [
            {
                "username": "alex_student",
                "name": "Alex Johnson",
                "password": "password123",
                "role": "Student",
                "createdAt": "2026-08-10T12:00:00.000Z"
            },
            {
                "username": "sarah_m",
                "name": "Sarah Miller",
                "password": "studypassword",
                "role": "Student",
                "createdAt": "2026-08-10T12:30:00.000Z"
            }
        ]
        save_student_users(default_students, "Initial default students")
        return default_students

    try:
        with open(STUDENT_USERS_PY_FILE, "r", encoding="utf-8") as f:
            code = f.read()
        namespace = {}
        exec(code, namespace)
        users = namespace.get("STUDENT_USERS", [])
        return users if isinstance(users, list) else []
    except Exception as e:
        print(f"[ERROR] Reading admin/users_db.py: {e}")
        return []


def save_student_users(users_data, action_desc="Updated student database"):
    try:
        py_content = (
            '"""\n'
            'RangerMate Student Users Database\n'
            '---------------------------------\n'
            'Auto-generated Python database file containing student user accounts.\n'
            'When a user is added on the Admin page, this Python file is updated directly.\n'
            '"""\n\n'
            f"STUDENT_USERS = {json.dumps(users_data, indent=2)}\n"
        )
        with open(STUDENT_USERS_PY_FILE, "w", encoding="utf-8") as f:
            f.write(py_content)

        login_users_file = os.path.join(LOGIN_DIR, "users_db.py")
        if os.path.exists(LOGIN_DIR):
            with open(login_users_file, "w", encoding="utf-8") as f:
                f.write(py_content)

        git_auto_sync(STUDENT_USERS_PY_FILE, action_desc)
        return True
    except Exception as e:
        print(f"[ERROR] Writing admin/users_db.py: {e}")
        return False



# --- LIBRARY RESOURCES DB HELPERS ---
def load_library_resources():
    if not os.path.exists(LIBRARY_PY_FILE):
        default_resources = {
            "RangerMate Guides": [
                {
                    "id": "res_101",
                    "title": "Getting Started with RangerMate",
                    "desc": "A quick walkthrough of all the features to get you up and running.",
                    "link": "#",
                    "type": "Guide",
                    "createdAt": "2026-08-10T12:00:00.000Z"
                },
                {
                    "id": "res_102",
                    "title": "Mastering the Focus Timer",
                    "desc": "Learn how to use the Pomodoro technique to maximize your study sessions.",
                    "link": "#",
                    "type": "Guide",
                    "createdAt": "2026-08-10T12:05:00.000Z"
                }
            ],
            "Recommended Books": [
                {
                    "id": "res_201",
                    "title": "Atomic Habits by James Clear",
                    "desc": "An easy and proven way to build good habits and break bad ones.",
                    "link": "https://www.amazon.com/Atomic-Habits-Proven-Build-Breaks/dp/0735211299",
                    "type": "Book",
                    "createdAt": "2026-08-10T12:10:00.000Z"
                },
                {
                    "id": "res_202",
                    "title": "Deep Work by Cal Newport",
                    "desc": "Rules for focused success in a distracted world.",
                    "link": "https://www.amazon.com/Deep-Work-Focused-Success-Distracted/dp/1455586692",
                    "type": "Book",
                    "createdAt": "2026-08-10T12:15:00.000Z"
                }
            ]
        }
        save_library_resources(default_resources, "Initial default library resources")
        return default_resources

    try:
        with open(LIBRARY_PY_FILE, "r", encoding="utf-8") as f:
            code = f.read()
        namespace = {}
        exec(code, namespace)
        resources = namespace.get("LIBRARY_RESOURCES", {})
        return resources if isinstance(resources, dict) else {}
    except Exception as e:
        print(f"[ERROR] Reading admin/library_db.py: {e}")
        return {}


def save_library_resources(resources_data, action_desc="Updated library resources database"):
    try:
        py_content = (
            '"""\n'
            'RangerMate Library Resources Database\n'
            '--------------------------------------\n'
            'Auto-generated Python database file containing Library categories and resources.\n'
            'When resources are added, edited, or deleted on the Admin Portal, this Python file is updated directly.\n'
            '"""\n\n'
            f"LIBRARY_RESOURCES = {json.dumps(resources_data, indent=2)}\n"
        )
        with open(LIBRARY_PY_FILE, "w", encoding="utf-8") as f:
            f.write(py_content)
        git_auto_sync(LIBRARY_PY_FILE, action_desc)
        return True
    except Exception as e:
        print(f"[ERROR] Writing admin/library_db.py: {e}")
        return False


def merge_to_master():
    try:
        subprocess.run(["git", "add", "admin/users_db.py", "admin/admin_users_db.py", "admin/library_db.py", "login/users_db.py"], cwd=PROJECT_ROOT, check=True)
        
        status_out = subprocess.check_output(["git", "status", "--porcelain"], cwd=PROJECT_ROOT, text=True)
        if status_out.strip():
            subprocess.run(["git", "commit", "-m", "Admin Portal: Save changes & merge to main/master"], cwd=PROJECT_ROOT, check=True)
        
        # Auto-fetch and merge remote main to avoid non-fast-forward push rejections
        subprocess.run(["git", "fetch", "origin"], cwd=PROJECT_ROOT, capture_output=True)
        subprocess.run(["git", "merge", "origin/main", "-m", "Merge remote main into local branch"], cwd=PROJECT_ROOT, capture_output=True)

        branch_out = subprocess.check_output(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=PROJECT_ROOT, text=True).strip()
        res_main = subprocess.run(["git", "push", "origin", f"{branch_out}:main"], cwd=PROJECT_ROOT, capture_output=True, text=True)
        res_master = subprocess.run(["git", "push", "origin", f"{branch_out}:master"], cwd=PROJECT_ROOT, capture_output=True, text=True)
        res_branch = subprocess.run(["git", "push", "origin", branch_out], cwd=PROJECT_ROOT, capture_output=True, text=True)
        
        if res_main.returncode == 0 or res_master.returncode == 0 or res_branch.returncode == 0:
            print("[GIT MERGE MASTER] Successfully merged database code to production master/main branch!")
            return True, "Successfully merged user database code to production master/main code!"
        else:
            err = (res_main.stderr or res_master.stderr or res_branch.stderr or "Push rejected").strip()
            return False, f"Git push failed: {err}"
    except Exception as e:
        print(f"[GIT MERGE MASTER ERROR] {e}")
        return False, str(e)


class RangerMateAdminHandler(SimpleHTTPRequestHandler):

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def _send_json(self, status_code, data):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        body = json.dumps(data).encode("utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_body_json(self):
        content_length = int(self.headers.get("Content-Length", 0))
        if content_length == 0:
            return {}
        body = self.rfile.read(content_length).decode("utf-8")
        try:
            return json.loads(body)
        except Exception:
            return {}

    def translate_path(self, path):
        parsed = urllib.parse.urlparse(path)
        clean_path = parsed.path.rstrip('/')

        if clean_path in ['/admin/login', '/admin/login.html']:
            return os.path.join(ADMIN_DIR, "login.html")
        elif clean_path in ['/admin/admin_users', '/admin/admin_users.html']:
            return os.path.join(ADMIN_DIR, "admin_users.html")
        elif clean_path in ['/admin/users', '/admin/users.html', '/admin/users/']:
            return os.path.join(ADMIN_DIR, "users.html")
        elif clean_path in ['/admin/library', '/admin/library.html', '/admin/library/']:
            return os.path.join(ADMIN_DIR, "library.html")
        elif clean_path in ['', '/admin', '/admin/', '/admin/index.html']:
            return os.path.join(ADMIN_DIR, "admin_users.html")
        elif clean_path in ['/login', '/login/', '/login/index.html', '/index.html']:
            return os.path.join(LOGIN_DIR, "index.html")

        rel_path = clean_path.lstrip('/')
        
        admin_path = os.path.join(ADMIN_DIR, rel_path.replace('admin/', ''))
        if os.path.isfile(admin_path):
            return admin_path

        login_path = os.path.join(LOGIN_DIR, rel_path.replace('login/', ''))
        if os.path.isfile(login_path):
            return login_path

        project_path = os.path.join(PROJECT_ROOT, rel_path)
        if os.path.isfile(project_path):
            return project_path

        return project_path

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path.rstrip('/')

        if path in ["/api/admin/users"]:
            users = load_admin_users()
            self._send_json(200, {"success": True, "users": users})
            return
        elif path in ["/api/users", "/api/student/users"]:
            users = load_student_users()
            self._send_json(200, {"success": True, "users": users})
            return
        elif path in ["/api/library/resources", "/api/resources"]:
            resources = load_library_resources()
            self._send_json(200, {"success": True, "resources": resources})
            return
        elif path in ["/api/settings", "/api/user/profile"]:
            students = load_student_users()
            self._send_json(200, {"success": True, "profile": students[0] if students else {}})
            return
        elif path in ["/api/levels/leaderboard", "/api/leaderboard"]:
            students = load_student_users()
            board = get_leaderboard(students) if callable(get_leaderboard) else []
            self._send_json(200, {
                "success": True,
                "leaderboard": board,
                "max_xp": MAX_XP,
                "max_level": MAX_LEVEL
            })
            return

        super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path.rstrip('/')
        data = self._read_body_json()

        if path in ["/api/levels/verify-session", "/api/verify-study"]:
            try:
                from Levels.levels import verify_study_session
                res = verify_study_session(data)
                self._send_json(200, res)
            except Exception as e:
                self._send_json(400, {"is_valid": False, "level_increment": 0, "reason": str(e)})
            return

        elif path in ["/api/admin/merge-master", "/api/admin/merge"]:
            ok, msg = merge_to_master()
            if ok:
                self._send_json(200, {"success": True, "message": msg})
            else:
                self._send_json(500, {"success": False, "message": msg})
            return

        elif path in ["/api/user/profile/update", "/api/settings/profile", "/api/settings/profile/update"]:
            name = str(data.get("name", "")).strip()
            email = str(data.get("email", "")).strip()
            old_name = str(data.get("oldName", "")).strip()
            
            if not name:
                self._send_json(400, {"success": False, "message": "Full Name is required."})
                return
            
            students = load_student_users()
            updated = False
            for s in students:
                if (email and s.get("username", "").lower() == email.lower()) or (name and s.get("name", "").lower() == name.lower()) or (old_name and s.get("name", "").lower() == old_name.lower()):
                    s["name"] = name
                    if email:
                        s["username"] = email
                    updated = True
                    break
            
            if not updated and len(students) > 0:
                students[0]["name"] = name
                if email: students[0]["username"] = email
                updated = True

            if updated:
                save_student_users(students, f"Update profile for {name}")
                ok_push, push_msg = merge_to_master()
                if ok_push:
                    self._send_json(200, {"success": True, "message": "Profile saved in Python code & merged to master code!"})
                else:
                    self._send_json(200, {"success": True, "message": f"Profile saved in Python code! (Push notice: {push_msg})"})
            else:
                self._send_json(404, {"success": False, "message": "User not found in Python code."})
            return

        # --- ADMIN USERS ENDPOINTS ---
        if path == "/api/admin/login":
            login_id = str(data.get("username", "") or data.get("email", "")).strip().lower()
            password = str(data.get("password", "")).strip()

            if not login_id or not password:
                self._send_json(400, {"success": False, "message": "Username and password required."})
                return

            admins = load_admin_users()
            matched = None
            for a in admins:
                u_user = str(a.get("username", "")).strip().lower()
                u_name = str(a.get("name", "")).strip().lower()
                u_pass = str(a.get("password", "")).strip()
                u_prefix = u_user.split('@')[0] if '@' in u_user else u_user

                if (login_id in (u_user, u_prefix, u_name)) and password == u_pass:
                    matched = a
                    break

            if matched:
                self._send_json(200, {
                    "success": True,
                    "token": f"admin-token-{matched['username']}",
                    "user": {
                        "username": matched["username"],
                        "name": matched["name"],
                        "role": matched.get("role", "Administrator")
                    }
                })
            else:
                self._send_json(401, {"success": False, "message": "Invalid Admin username or password."})
            return


        elif path == "/api/admin/users":
            username = str(data.get("username", "")).strip()
            name = str(data.get("name", "")).strip()
            password = str(data.get("password", "")).strip()

            if not username or not name or not password:
                self._send_json(400, {"success": False, "message": "Username, name, and password required."})
                return

            admins = load_admin_users()
            for a in admins:
                if a.get("username", "").lower() == username.lower():
                    self._send_json(400, {"success": False, "message": f"Admin user '{username}' already exists."})
                    return

            new_admin = {
                "username": username,
                "name": name,
                "password": password,
                "role": "Administrator",
                "createdAt": datetime.datetime.utcnow().isoformat() + "Z"
            }
            admins.append(new_admin)
            if save_admin_users(admins, f"Added admin user '{username}'"):
                print(f"[ADMIN SERVER] Added Admin: {username} ({name}) -> admin/admin_users_db.py")
                self._send_json(201, {"success": True, "message": "Admin user added successfully to admin/admin_users_db.py!", "user": new_admin, "users": admins})
            else:
                self._send_json(500, {"success": False, "message": "Failed to save admin user."})
            return

        elif path in ["/api/admin/users/edit", "/api/admin/users/update"]:
            old_username = str(data.get("oldUsername", "") or data.get("username", "")).strip()
            new_username = str(data.get("newUsername", "") or data.get("username", "")).strip()
            name = str(data.get("name", "")).strip()
            password = str(data.get("password", "")).strip()

            if not old_username or not name:
                self._send_json(400, {"success": False, "message": "Username and Name required."})
                return

            admins = load_admin_users()
            updated = False
            for a in admins:
                if a.get("username", "").lower() == old_username.lower():
                    a["name"] = name
                    if new_username: a["username"] = new_username
                    if password: a["password"] = password
                    updated = True
                    break

            if updated:
                save_admin_users(admins, f"Updated admin user '{new_username or old_username}'")
                self._send_json(200, {"success": True, "message": f"Admin user '{new_username or old_username}' updated successfully!", "users": admins})
            else:
                self._send_json(404, {"success": False, "message": f"Admin user '{old_username}' not found."})
            return

        elif path in ["/api/admin/users/delete"]:
            username = str(data.get("username", "")).strip()
            if not username:
                self._send_json(400, {"success": False, "message": "Username required."})
                return

            admins = load_admin_users()
            filtered = [a for a in admins if a.get("username", "").lower() != username.lower()]
            if len(filtered) == len(admins):
                self._send_json(404, {"success": False, "message": f"Admin user '{username}' not found."})
                return

            save_admin_users(filtered, f"Deleted admin user '{username}'")
            self._send_json(200, {"success": True, "message": f"Admin user '{username}' deleted.", "users": filtered})
            return

        # --- STUDENT USERS ENDPOINTS ---
        elif path in ["/api/users/edit", "/api/users/update", "/api/student/users/edit"]:
            old_username = str(data.get("oldUsername", "") or data.get("username", "")).strip()
            new_username = str(data.get("newUsername", "") or data.get("username", "")).strip()
            name = str(data.get("name", "")).strip()
            password = str(data.get("password", "")).strip()

            if not old_username or not name:
                self._send_json(400, {"success": False, "message": "Username and Name required."})
                return

            students = load_student_users()
            updated = False
            for s in students:
                if s.get("username", "").lower() == old_username.lower():
                    s["name"] = name
                    if new_username: s["username"] = new_username
                    if password: s["password"] = password
                    updated = True
                    break

            if updated:
                save_student_users(students, f"Updated student user '{new_username or old_username}'")
                self._send_json(200, {"success": True, "message": f"Student user '{new_username or old_username}' updated successfully!", "users": students})
            else:
                self._send_json(404, {"success": False, "message": f"Student user '{old_username}' not found."})
            return

        # --- STUDENT USERS ENDPOINTS ---
        elif path == "/api/users" or path == "/api/student/users":
            username = str(data.get("username", "")).strip()
            name = str(data.get("name", "")).strip()
            password = str(data.get("password", "")).strip()

            if not username or not name or not password:
                self._send_json(400, {"success": False, "message": "Username, name, and password required."})
                return

            students = load_student_users()
            for s in students:
                if s.get("username", "").lower() == username.lower():
                    self._send_json(400, {"success": False, "message": f"Student user '{username}' already exists."})
                    return

            new_student = {
                "username": username,
                "name": name,
                "password": password,
                "role": "Student",
                "createdAt": datetime.datetime.utcnow().isoformat() + "Z"
            }
            students.append(new_student)
            if save_student_users(students, f"Added student user '{username}'"):
                print(f"[ADMIN SERVER] Added Student: {username} ({name}) -> admin/users_db.py")
                self._send_json(201, {"success": True, "message": "Student user added successfully to admin/users_db.py!", "user": new_student, "users": students})
            else:
                self._send_json(500, {"success": False, "message": "Failed to save student user."})
            return

        elif path == "/api/users/delete":
            username = str(data.get("username", "")).strip()
            if not username:
                self._send_json(400, {"success": False, "message": "Username required."})
                return

            students = load_student_users()
            filtered = [s for s in students if s.get("username", "").lower() != username.lower()]
            if len(filtered) == len(students):
                self._send_json(404, {"success": False, "message": f"Student user '{username}' not found."})
                return

            save_student_users(filtered, f"Deleted student user '{username}'")
            self._send_json(200, {"success": True, "message": f"Student user '{username}' deleted.", "users": filtered})
            return

        elif path == "/api/login":
            login_id = str(data.get("email", "") or data.get("username", "")).strip().lower()
            password = str(data.get("password", ""))

            if not login_id or not password:
                self._send_json(400, {"success": False, "message": "Please fill in all fields."})
                return

            students = load_student_users()
            matched = None
            for s in students:
                u_user = str(s.get("username", "")).lower()
                u_name = str(s.get("name", "")).lower()
                u_pass = str(s.get("password", ""))
                if (login_id == u_user or login_id == u_name or login_id.split("@")[0] == u_user) and password == u_pass:
                    matched = s
                    break

            if matched:
                self._send_json(200, {
                    "success": True,
                    "token": f"student-token-{matched['username']}",
                    "user": {
                        "username": matched["username"],
                        "name": matched["name"],
                        "role": matched.get("role", "Student Member"),
                        "email": f"{matched['username']}@student.rangermate.edu"
                    }
                })
            else:
                self._send_json(401, {"success": False, "message": "Invalid username or password."})
            return

        # --- LIBRARY RESOURCES ENDPOINTS ---
        elif path in ["/api/library/resources", "/api/library/resources/add"]:
            title = str(data.get("title", "")).strip()
            desc = str(data.get("desc", "") or data.get("description", "")).strip()
            link = str(data.get("link", "") or data.get("url", "")).strip()
            res_type = str(data.get("type", "Website")).strip()
            category = str(data.get("category", "General")).strip() or "General"

            if not title:
                self._send_json(400, {"success": False, "message": "Resource title is required."})
                return

            resources = load_library_resources()
            if category not in resources:
                resources[category] = []

            res_id = f"res_{int(datetime.datetime.utcnow().timestamp() * 1000)}"
            new_item = {
                "id": res_id,
                "title": title,
                "desc": desc,
                "link": link or "#",
                "type": res_type,
                "createdAt": datetime.datetime.utcnow().isoformat() + "Z"
            }

            resources[category].append(new_item)

            if save_library_resources(resources, f"Added library resource '{title}' under category '{category}'"):
                print(f"[ADMIN SERVER] Added Library Resource: {title} ({category}) -> admin/library_db.py")
                self._send_json(201, {
                    "success": True,
                    "message": f"Resource '{title}' added successfully to category '{category}'!",
                    "item": new_item,
                    "resources": resources
                })
            else:
                self._send_json(500, {"success": False, "message": "Failed to save library resource."})
            return

        elif path in ["/api/library/resources/edit", "/api/library/resources/update"]:
            res_id = str(data.get("id", "")).strip()
            title = str(data.get("title", "")).strip()
            desc = str(data.get("desc", "") or data.get("description", "")).strip()
            link = str(data.get("link", "") or data.get("url", "")).strip()
            res_type = str(data.get("type", "Website")).strip()
            category = str(data.get("category", "General")).strip() or "General"
            old_category = str(data.get("oldCategory", "")).strip()

            if not res_id or not title:
                self._send_json(400, {"success": False, "message": "Resource ID and Title required."})
                return

            resources = load_library_resources()
            found_item = None
            found_cat = None

            # Find the item
            for cat_name, items in list(resources.items()):
                for idx, item in enumerate(items):
                    if item.get("id") == res_id or (item.get("title", "").lower() == title.lower() and cat_name == (old_category or category)):
                        found_item = item
                        found_cat = cat_name
                        items.pop(idx)
                        if not items:
                            del resources[cat_name]
                        break
                if found_item:
                    break

            if not found_item:
                # If not found by ID, search by title globally
                for cat_name, items in list(resources.items()):
                    for idx, item in enumerate(items):
                        if item.get("title", "").lower() == title.lower():
                            found_item = item
                            found_cat = cat_name
                            items.pop(idx)
                            if not items:
                                del resources[cat_name]
                            break
                    if found_item:
                        break

            if not found_item:
                found_item = {"id": res_id, "createdAt": datetime.datetime.utcnow().isoformat() + "Z"}

            found_item["title"] = title
            found_item["desc"] = desc
            found_item["link"] = link or "#"
            found_item["type"] = res_type

            if category not in resources:
                resources[category] = []
            resources[category].append(found_item)

            save_library_resources(resources, f"Updated library resource '{title}'")
            self._send_json(200, {
                "success": True,
                "message": f"Resource '{title}' updated successfully!",
                "resources": resources
            })
            return

        elif path in ["/api/library/resources/delete", "/api/library/resources/remove"]:
            res_id = str(data.get("id", "")).strip()
            title = str(data.get("title", "")).strip()
            category = str(data.get("category", "")).strip()

            if not res_id and not title:
                self._send_json(400, {"success": False, "message": "Resource ID or Title required."})
                return

            resources = load_library_resources()
            deleted = False

            for cat_name, items in list(resources.items()):
                if category and cat_name != category:
                    continue
                for idx, item in enumerate(items):
                    if (res_id and item.get("id") == res_id) or (title and item.get("title", "").lower() == title.lower()):
                        items.pop(idx)
                        deleted = True
                        if not items:
                            del resources[cat_name]
                        break
                if deleted:
                    break

            if deleted:
                save_library_resources(resources, f"Deleted library resource '{title or res_id}'")
                self._send_json(200, {
                    "success": True,
                    "message": "Resource deleted successfully.",
                    "resources": resources
                })
            else:
                self._send_json(404, {"success": False, "message": "Resource not found."})
            return

        self._send_json(404, {"success": False, "message": "Endpoint not found."})


class ReuseAddrHTTPServer(HTTPServer):
    allow_reuse_address = True

def run_server(port=PORT):
    os.chdir(PROJECT_ROOT)
    
    ports_to_try = [port, 5060, 5061, 5062, 5063, 5064, 5065, 5050, 3000, 8080, 8000]
    seen = set()
    unique_ports = [p for p in ports_to_try if not (p in seen or seen.add(p))]

    httpd = None
    selected_port = port

    for p in unique_ports:
        try:
            server_address = ("0.0.0.0", p)
            httpd = ReuseAddrHTTPServer(server_address, RangerMateAdminHandler)
            selected_port = p
            break
        except OSError as err:
            if err.errno in (48, 98):
                continue
            raise err

    if not httpd:
        print(f"[ERROR] Could not bind Admin server to any candidate port: {unique_ports}")
        sys.exit(1)

    print(f"\n=======================================================")
    print(f"🐍 RangerMate Admin Server ACTIVE on http://127.0.0.1:{selected_port}")
    print(f"   👉 Admin Login:    http://127.0.0.1:{selected_port}/admin/login.html")
    print(f"   👉 Admin Portal:   http://127.0.0.1:{selected_port}/admin/")
    print(f"   👉 Library Admin:  http://127.0.0.1:{selected_port}/admin/library.html")
    print(f"   👉 Student Login:  http://127.0.0.1:{selected_port}/login/")
    print(f"   📁 Admin DB:      {ADMIN_USERS_PY_FILE}")
    print(f"   📁 Student DB:    {STUDENT_USERS_PY_FILE}")
    print(f"   📁 Library DB:    {LIBRARY_PY_FILE}")
    print(f"=======================================================\n")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[INFO] Stopping RangerMate Admin server.")
        httpd.server_close()


if __name__ == "__main__":
    port_arg = int(sys.argv[1]) if len(sys.argv) > 1 else PORT
    run_server(port_arg)
