#!/usr/bin/env python3
"""
Unit Test Suite for RangerMate Settings Module (server/settings.py)
---------------------------------------------------------------------
Tests python functions in settings.py directly and verifies JSON persistence,
profile updates, theme config, timer settings, AI connectivity, security updates,
system diagnostics, and export/import functionality.
"""

import os
import sys
import json
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from settings import (
    load_settings,
    save_settings,
    get_all_settings,
    save_all_settings,
    get_profile_settings,
    save_profile_settings,
    get_theme_settings,
    save_theme_settings,
    get_timer_settings,
    save_timer_settings,
    get_preference_settings,
    save_preference_settings,
    get_notification_settings,
    save_notification_settings,
    trigger_test_notification,
    get_ai_settings,
    save_ai_settings,
    test_ai_connection,
    get_security_settings,
    update_password,
    toggle_2fa,
    get_system_diagnostics,
    clear_system_cache,
    export_settings,
    import_settings,
    reset_settings_to_defaults,
    SETTINGS_FILE
)


class TestRangerMateSettings(unittest.TestCase):

    def setUp(self):
        """Reset settings before each test."""
        reset_settings_to_defaults()

    def test_01_load_default_settings(self):
        """Verify default settings structure."""
        cfg = get_all_settings()
        self.assertIn("profile", cfg)
        self.assertIn("theme", cfg)
        self.assertIn("timer", cfg)
        self.assertIn("ai", cfg)
        self.assertEqual(cfg["profile"]["name"], "Alex Johnson")
        self.assertEqual(cfg["theme"]["currentTheme"], "dark")
        self.assertEqual(cfg["timer"]["focus"], 25)

    def test_02_update_profile_settings(self):
        """Test profile save function in settings.py."""
        updated = save_profile_settings({
            "name": "Prof. Alan Turing",
            "school": "Cambridge University",
            "academicLevel": "PhD / Researcher",
            "targetHours": 6
        })
        self.assertEqual(updated["name"], "Prof. Alan Turing")
        self.assertEqual(updated["school"], "Cambridge University")
        self.assertEqual(updated["academicLevel"], "PhD / Researcher")
        
        # Verify persistence on reload
        loaded = get_profile_settings()
        self.assertEqual(loaded["name"], "Prof. Alan Turing")

    def test_03_update_theme_settings(self):
        """Test theme configuration functions."""
        updated = save_theme_settings({"currentTheme": "cyberpunk", "fontSize": "large"})
        self.assertEqual(updated["currentTheme"], "cyberpunk")
        self.assertEqual(get_theme_settings()["currentTheme"], "cyberpunk")

    def test_04_update_timer_and_quiet_hours(self):
        """Test timer settings and quiet hours."""
        timer_cfg = save_timer_settings({
            "focus": 50,
            "shortBreak": 10,
            "quietHoursEnabled": True,
            "quietHoursStart": "23:00"
        })
        self.assertEqual(timer_cfg["focus"], 50)
        self.assertTrue(timer_cfg["quietHoursEnabled"])

    def test_05_ai_settings_and_test_connection(self):
        """Test AI settings management and test connection."""
        ai_cfg = save_ai_settings({
            "model": "gpt-4o",
            "temperature": 0.3,
            "tutorPersona": "Exam Drillmaster"
        })
        self.assertEqual(ai_cfg["model"], "gpt-4o")
        self.assertEqual(ai_cfg["temperature"], 0.3)

        conn_test = test_ai_connection()
        self.assertIn("status", conn_test)
        self.assertIn("service", conn_test)

    def test_06_security_and_2fa(self):
        """Test password update & 2FA toggles."""
        ok, msg = update_password("oldpass", "newsecret123")
        self.assertTrue(ok)
        self.assertIn("updated", msg.lower())

        res_2fa = toggle_2fa(True)
        self.assertTrue(res_2fa["twoFactorEnabled"])
        self.assertTrue(get_security_settings()["twoFactorEnabled"])

    def test_07_system_diagnostics_and_cache(self):
        """Test system diagnostics info & cache clearing."""
        diag = get_system_diagnostics()
        self.assertIn("pythonVersion", diag)
        self.assertIn("storageUsedMb", diag)
        self.assertGreater(diag["storageUsedMb"], 0)

        ok, msg = clear_system_cache()
        self.assertTrue(ok)

    def test_08_export_and_import(self):
        """Test export snapshot and import settings restoration."""
        exported = export_settings()
        self.assertIn("exportTimestamp", exported)
        self.assertEqual(exported["profile"]["name"], "Alex Johnson")

        # Import new state
        import_payload = {
            "profile": {"name": "Grace Hopper", "school": "Vassar College"},
            "theme": {"currentTheme": "emerald"}
        }
        ok, msg = import_settings(import_payload)
        self.assertTrue(ok)

        self.assertEqual(get_profile_settings()["name"], "Grace Hopper")
        self.assertEqual(get_theme_settings()["currentTheme"], "emerald")


if __name__ == "__main__":
    unittest.main()
