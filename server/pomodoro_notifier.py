#!/usr/bin/env python3
"""
RangerMate Real macOS Pomodoro Notifier
---------------------------------------
Runs a focus session in Python and sends REAL macOS desktop notifications
with custom alert sounds when study sessions finish and break periods start.
"""

import sys
import os
import time
import argparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from notifier import send_notification


def run_pomodoro(work_minutes: float = 25.0, break_minutes: float = 5.0, cycles: int = 1):
    print("=" * 60)
    print(f"⏱️ Starting Pomodoro Focus Session: {cycles} cycle(s)")
    print(f"📚 Work Interval: {work_minutes} min | ☕ Break Interval: {break_minutes} min")
    print("=" * 60)

    # Initial notification
    send_notification(
        title="RangerMate Focus Timer",
        subtitle="Session Started",
        message=f"Focus time! Stay focused for {work_minutes} minute(s).",
        sound="Hero"
    )

    for cycle in range(1, cycles + 1):
        print(f"\n⚡ Cycle {cycle}/{cycles}: Working for {work_minutes} minute(s)...")
        time.sleep(work_minutes * 60)

        # Work complete notification
        send_notification(
            title="RangerMate Pomodoro",
            subtitle=f"Work Interval {cycle} Complete! 🎉",
            message=f"Great job! Time for a {break_minutes} minute break.",
            sound="Glass"
        )

        if cycle < cycles:
            print(f"☕ Cycle {cycle}/{cycles}: Taking break for {break_minutes} minute(s)...")
            time.sleep(break_minutes * 60)

            # Break complete notification
            send_notification(
                title="RangerMate Pomodoro",
                subtitle="Break Time Over! 🔔",
                message=f"Break finished! Starting cycle {cycle + 1} of {cycles}.",
                sound="Ping"
            )

    print("\n🏁 All Pomodoro cycles finished! Congratulations!")
    send_notification(
        title="RangerMate Pomodoro Finished",
        subtitle="All Sessions Complete! 🏆",
        message=f"You successfully completed {cycles} focus session(s)!",
        sound="Purr"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Real macOS Pomodoro Timer with Desktop Notifications.")
    parser.add_argument("-w", "--work", type=float, default=25.0, help="Work duration in minutes (default: 25)")
    parser.add_argument("-b", "--break-time", type=float, default=5.0, help="Break duration in minutes (default: 5)")
    parser.add_argument("-c", "--cycles", type=int, default=1, help="Number of cycles (default: 1)")
    args = parser.parse_args()

    run_pomodoro(work_minutes=args.work, break_minutes=args.break_time, cycles=args.cycles)
