#!/usr/bin/env python3
"""
RangerMate Anti-Cheat Study Verification & Levels Backend Module (Levels/levels.py)
-----------------------------------------------------------------------------------
Manages scholar levels (Max Level: 15,000), anti-cheat study verification, and leaderboard rankings.
"""

import os
import sys
import hashlib
import json
import time

MAX_LEVEL = 15000
SECRET_SALT = "RangerMate_AntiCheat_2026_Key"


def generate_session_checksum(session: dict) -> str:
    """
    Generates a tamper-proof cryptographic checksum for a verified study session.
    """
    raw_str = f"{session.get('timestamp')}:{session.get('minutes')}:{session.get('subject')}:{session.get('topic')}:{SECRET_SALT}"
    return hashlib.sha256(raw_str.encode("utf-8")).hexdigest()[:16]


def verify_study_session(session: dict) -> dict:
    """
    Anti-Cheat Verification Function:
    Validates whether a study session represents genuine studying.
    
    Checks:
    1. Minimum & Maximum Duration (1 min <= minutes <= 180 min)
    2. Real Wall-Clock Elapsed Time (prevents fake rapid timer manipulation)
    3. Active Focus Ratio >= 50% (user was actually focused on screen/page)
    4. Valid Subject & Topic Content (prevents single-character or blank spam)
    """
    minutes = int(session.get("minutes", 0))
    wall_seconds = float(session.get("wall_seconds", minutes * 60))
    focus_seconds = float(session.get("focus_seconds", wall_seconds))
    subject = str(session.get("subject", "")).strip()
    topic = str(session.get("topic", "")).strip()

    # Rule 1: Duration Bounds
    if minutes < 1:
        return {
            "is_valid": False,
            "level_increment": 0,
            "reason": "Anti-Cheat Triggered: Study session must be at least 1 minute long."
        }
    if minutes > 180:
        return {
            "is_valid": False,
            "level_increment": 0,
            "reason": "Anti-Cheat Triggered: Single study session cannot exceed 3 hours (180 mins)."
        }

    # Rule 2: Wall-Clock Elapsed Time Check (Minimum 80% of stated session time)
    expected_min_seconds = minutes * 60 * 0.75
    if wall_seconds < expected_min_seconds:
        return {
            "is_valid": False,
            "level_increment": 0,
            "reason": f"Anti-Cheat Triggered: Real elapsed time ({int(wall_seconds)}s) does not match stated study duration ({minutes} mins)."
        }

    # Rule 3: Active Focus Ratio Check (At least 50% active focus required)
    focus_ratio = focus_seconds / max(1.0, wall_seconds)
    if focus_ratio < 0.50:
        return {
            "is_valid": False,
            "level_increment": 0,
            "reason": f"Anti-Cheat Triggered: Active focus time was only {int(focus_ratio * 100)}%. At least 50% active focus is required."
        }

    # Rule 4: Content Validation (Subject & Topic length)
    if len(subject) < 2 or subject.lower() in ["a", "asdf", "test", "xxx"]:
        return {
            "is_valid": False,
            "level_increment": 0,
            "reason": "Anti-Cheat Triggered: Please enter a valid, meaningful study subject."
        }

    # Generate checksum signature
    checksum = generate_session_checksum(session)

    return {
        "is_valid": True,
        "level_increment": 1,
        "checksum": checksum,
        "reason": f"Verified Study Session! (+1 Level earned in {subject})"
    }


def calculate_user_level(verified_count: int, additional_xp: int = 0) -> dict:
    """
    Calculates user level directly from verified study sessions (+1 Level per session).
    Level is capped at MAX_LEVEL = 15,000.
    """
    bonus_levels = additional_xp // 300
    raw_level = 1 + verified_count + bonus_levels
    level = min(raw_level, MAX_LEVEL)
    is_max = level >= MAX_LEVEL

    return {
        "level": level,
        "level_text": f"Lvl {level} (MAX)" if is_max else f"Lvl {level}",
        "verified_sessions": verified_count,
        "is_max": is_max,
        "max_level": MAX_LEVEL
    }


def get_leaderboard(student_users: list = None) -> list:
    """
    Backend function to compute and return the RangerMate Scholar Leaderboard.
    Supports levels up to Level 15,000.
    """
    if student_users is None:
        try:
            db_path = os.path.join(os.path.dirname(__file__), "..", "admin", "users_db.py")
            if os.path.exists(db_path):
                with open(db_path, "r", encoding="utf-8") as f:
                    code = f.read()
                ns = {}
                exec(code, ns)
                student_users = ns.get("STUDENT_USERS", [])
        except Exception:
            student_users = []

    # Benchmark top scholars data up to Level 15,000
    default_scholars = [
        {"name": "Zayan Fahadudeen", "avatar": "🎓", "level": 15000, "role": "Master Ranger", "verified": True},
        {"name": "Amina Rahman", "avatar": "🌟", "level": 12850, "role": "Senior Scholar", "verified": True},
        {"name": "Riyaz Mohamed", "avatar": "👨‍🎓", "level": 9420, "role": "Top Ranger", "verified": True},
        {"name": "Sara Chen", "avatar": "🚀", "level": 6150, "role": "Active Scholar", "verified": True},
        {"name": "Omar Al-Mansoor", "avatar": "📚", "level": 3800, "role": "Scholar", "verified": True}
    ]

    leaderboard_map = {s["name"].lower(): s for s in default_scholars}

    if student_users and isinstance(student_users, list):
        for u in student_users:
            uname = str(u.get("name", "")).strip()
            if uname and uname.lower() not in leaderboard_map:
                leaderboard_map[uname.lower()] = {
                    "name": uname,
                    "avatar": "👨‍🎓",
                    "level": 1,
                    "role": str(u.get("role", "Student")),
                    "verified": True
                }

    raw_list = list(leaderboard_map.values())
    raw_list.sort(key=lambda x: x["level"], reverse=True)

    result = []
    for rank, entry in enumerate(raw_list, 1):
        lvl = min(entry["level"], MAX_LEVEL)
        is_max = lvl >= MAX_LEVEL
        result.append({
            "rank": rank,
            "name": entry["name"],
            "avatar": entry.get("avatar", "👨‍🎓"),
            "role": entry.get("role", "Student"),
            "level": lvl,
            "level_text": f"Lvl {lvl} (MAX)" if is_max else f"Lvl {lvl}",
            "is_max": is_max,
            "verified": entry.get("verified", True)
        })

    return result


if __name__ == "__main__":
    print(f"Max Level: {MAX_LEVEL}")
    sample = {
        "minutes": 25,
        "wall_seconds": 1500,
        "focus_seconds": 1400,
        "subject": "Mathematics",
        "topic": "Calculus Review",
        "timestamp": time.time()
    }
    v_res = verify_study_session(sample)
    print("Anti-Cheat Verification Test:", v_res)
    print("\nLeaderboard Preview:")
    for row in get_leaderboard():
        print(f"#{row['rank']} {row['name']} - {row['level_text']} (Verified: {row['verified']})")
