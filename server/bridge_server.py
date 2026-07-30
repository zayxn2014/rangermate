#!/usr/bin/env python3
"""
RangerMate Bridge Server
------------------------
Entry point script that runs the RangerMate backend server on port 5050.
Provides endpoints for:
- In-App Notifications (/api/notify)
- AI Assistant Proxy (/api/chat)
"""

from web_notif_server import run_server, PORT

if __name__ == "__main__":
    run_server(PORT)
