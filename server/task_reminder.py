#!/usr/bin/env python3
"""
RangerMate Real macOS Task & Goal Reminder Scheduler
---------------------------------------------------
Schedules real system desktop notifications for specific tasks, reminders, or study goals.
"""

import sys
import os
import time
import argparse
from typing import List, Dict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from notifier import send_notification


def add_scheduled_reminder(task_name: str, delay_minutes: float, category: str = "Task"):
    delay_seconds = delay_minutes * 60
    print(f"📌 Task Scheduled: '{task_name}' in {delay_minutes} minute(s) ({delay_seconds} seconds).")
    time.sleep(delay_seconds)
    send_notification(
        title=f"RangerMate {category} Reminder",
        subtitle=f"Time to work on: {task_name}",
        message=f"Reminder: {task_name}. Click to open your workspace!",
        sound="Ping"
    )
    print(f"✅ Real macOS notification triggered for task: '{task_name}'")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Schedule real macOS notifications for tasks & reminders.")
    parser.add_argument("task", type=str, help="Task name or reminder description")
    parser.add_argument("-m", "--minutes", type=float, default=1.0, help="Delay in minutes before reminder triggers")
    parser.add_argument("-cat", "--category", type=str, default="Study", help="Category label (e.g. Study, Break, Goal)")
    args = parser.parse_args()

    add_scheduled_reminder(task_name=args.task, delay_minutes=args.minutes, category=args.category)
