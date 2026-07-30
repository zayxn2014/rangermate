#!/usr/bin/env python3
"""
RangerMate Mobile App API Installer Helper
------------------------------------------
Tests API connectivity to RangerMate backend, verifies app info endpoint,
and installs/downloads mobile app package via API requests.
"""

import sys
import json
import urllib.request
import urllib.error

DEFAULT_API_URL = "http://localhost:5050"

def install_via_api(api_url=DEFAULT_API_URL):
    print("=" * 60)
    print("🚀 RangerMate Mobile App Installer via API")
    print("=" * 60)
    
    info_endpoint = f"{api_url}/api/app/info"
    print(f"📡 Requesting App Info from {info_endpoint}...")
    
    try:
        req = urllib.request.Request(info_endpoint, headers={"User-Agent": "RangerMate-Installer/1.0"})
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            print(f"✅ Connection Successful!")
            print(f"   App Name:      {data.get('app_name')}")
            print(f"   Version:       {data.get('version')}")
            print(f"   Platform:      {data.get('platform')}")
            print(f"   API Status:    {data.get('api_status')}")
            print(f"   Features:      {', '.join(data.get('features', []))}")
            print(f"   Install Command: {data.get('install_command')}")
            
    except Exception as e:
        print(f"❌ Failed to reach RangerMate API server at {api_url}: {e}")
        print("💡 Make sure bridge_server.py is running: python3 rangermate/server/bridge_server.py")
        sys.exit(1)
        
    download_endpoint = f"{api_url}/api/app/download"
    print(f"\n📦 Fetching Mobile App package from {download_endpoint}...")
    try:
        with urllib.request.urlopen(download_endpoint) as resp:
            content = resp.read()
            print(f"✅ Mobile App Package downloaded successfully ({len(content)} bytes)!")
            print("📱 Mobile App source location: /Users/fathima/RangerMate/rangermate_mobile")
    except Exception as e:
        print(f"⚠️ App download endpoint error: {e}")

if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_API_URL
    install_via_api(url)
