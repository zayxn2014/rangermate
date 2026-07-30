#!/usr/bin/env python3
"""
RangerMate In-App Web Notification Manager (Python)
--------------------------------------------------
Sends notifications directly to the RangerMate HTML web application's notification bell.
Displays the official RangerMate logo on every notification inside the web app drawer.
"""

import sys
import os
import time
import json
import urllib.request
import urllib.error
import argparse
from typing import Optional

API_URL = "http://localhost:5050/api/notify"


def send_notification(
    message: str,
    title: str = "RangerMate",
    subtitle: Optional[str] = None,
    sound: Optional[str] = "Glass",
    open_url: Optional[str] = None,
    category: str = "General",
    icon: str = "assets/images/favicon.png"
) -> bool:
    """
    Sends an in-app notification directly into the RangerMate HTML notification bell drawer.

    Args:
        message: Main text body of the notification.
        title: Notification header title.
        subtitle: Secondary subtitle line.
        sound: Sound type label.
        open_url: Optional action link.
        category: Category label (e.g. Pomodoro, Study, Task, System).
        icon: Path to RangerMate logo image.

    Returns:
        bool: True if dispatched to web app successfully, False otherwise.
    """
    full_message = f"{subtitle} - {message}" if subtitle else message
    payload = {
        "title": title,
        "message": full_message,
        "category": category,
        "icon": icon,
        "sound": sound
    }

    try:
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            API_URL,
            data=data,
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=3) as resp:
            if resp.status == 200:
                print(f"✅ In-App Web Notification sent to Notification Bell: '{title}' - '{full_message}'")
                return True
    except urllib.error.URLError as err:
        print(f"[Warning] Web Notification Server offline on {API_URL}. Local fallback active.", file=sys.stderr)
        return False
    except Exception as e:
        print(f"[Error] Failed to send web notification: {e}", file=sys.stderr)
        return False
    return False


def schedule_notification(
    delay_seconds: float,
    message: str,
    title: str = "RangerMate Reminder",
    subtitle: Optional[str] = None,
    category: str = "Reminder"
) -> None:
    """
    Waits for `delay_seconds` before sending an in-app notification to the notification bell drawer.
    """
    print(f"⏰ Timer set! Notification will appear in Notification Bell in {delay_seconds} seconds...")
    time.sleep(delay_seconds)
    send_notification(
        message=message,
        title=title,
        subtitle=subtitle,
        category=category
    )


def interactive_mode():
    """Interactive CLI prompt to send notifications to the HTML notification bell."""
    print("=" * 60)
    print("🔔 RangerMate Web-App Notification Generator")
    print("=" * 60)

    title = input("Enter Title [Default: RangerMate]: ").strip() or "RangerMate"
    message = input("Enter Message text: ").strip()
    if not message:
        print("⚠️ Message cannot be empty.")
        return

    category = input("Enter Category [Study/Task/Pomodoro/General]: ").strip() or "General"
    delay_str = input("Enter delay in seconds (0 for immediate): ").strip()
    try:
        delay = float(delay_str) if delay_str else 0.0
    except ValueError:
        delay = 0.0

    print("\n🚀 Sending to Web-App Notification Bell...")
    if delay > 0:
        schedule_notification(
            delay_seconds=delay,
            message=message,
            title=title,
            category=category
        )
    else:
        success = send_notification(
            message=message,
            title=title,
            category=category
        )
        if success:
            print("✅ Delivered to Notification Bell drawer!")
        else:
            print("⚠️ Server offline. Ensure `python3 server/bridge_server.py` is running.")


def main():
    parser = argparse.ArgumentParser(
        description="Send in-app notifications directly to the RangerMate HTML Notification Bell."
    )
    parser.add_argument("-m", "--message", type=str, help="Notification message body")
    parser.add_argument("-t", "--title", type=str, default="RangerMate", help="Notification title")
    parser.add_argument("-s", "--subtitle", type=str, help="Notification subtitle")
    parser.add_argument("-c", "--category", type=str, default="General", help="Category tag")
    parser.add_argument("-d", "--delay", type=float, default=0.0, help="Delay in seconds before sending")
    parser.add_argument("-i", "--interactive", action="store_true", help="Launch interactive prompt mode")
    parser.add_argument("--test", action="store_true", help="Send a test notification to the web app bell")

    args = parser.parse_args()

    if args.interactive:
        interactive_mode()
        return

    if args.test:
        print("🧪 Sending test notification to RangerMate Web App Notification Bell...")
        send_notification(
            title="RangerMate Goal Achieved! 🏆",
            subtitle="Daily Flashcards Completed",
            message="You completed 25 flashcards today! Keep up the momentum.",
            category="Study"
        )
        return

    if args.message:
        if args.delay > 0:
            schedule_notification(
                delay_seconds=args.delay,
                message=args.message,
                title=args.title,
                subtitle=args.subtitle,
                category=args.category
            )
        else:
            send_notification(
                message=args.message,
                title=args.title,
                subtitle=args.subtitle,
                category=args.category
            )
    else:
        interactive_mode()


if __name__ == "__main__":
    main()
