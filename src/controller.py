"""
System Controller Module
Executes desktop control actions (volume, media, brightness, screenshots)
triggered by gesture or voice commands.

Supports macOS (via osascript) and falls back to pyautogui for cross-platform.

Author: Arvinth Srinivasasekar
"""

import os
import sys
import platform
import subprocess
import datetime
import pyautogui

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from config.settings import VOLUME_STEP, BRIGHTNESS_STEP


class SystemController:
    """Execute system-level actions from gesture/voice commands."""

    def __init__(self):
        self.platform = platform.system()
        self._exit_requested = False
        print(f"🖥️  System controller initialised ({self.platform})")

    @property
    def should_exit(self) -> bool:
        return self._exit_requested

    def execute(self, action: str):
        """Execute a named action.

        Args:
            action: One of the action strings defined in config/settings.py
        """
        handler = getattr(self, f'_action_{action}', None)
        if handler:
            handler()
        else:
            print(f"⚠️  Unknown action: {action}")

    # ------------------------------------------------------------------
    # Volume control
    # ------------------------------------------------------------------
    def _action_volume_up(self):
        """Increase system volume."""
        if self.platform == 'Darwin':
            self._osascript(f'set volume output volume ((output volume of (get volume settings)) + {VOLUME_STEP})')
        else:
            for _ in range(VOLUME_STEP // 2):
                pyautogui.press('volumeup')
        print(f"🔊 Volume up (+{VOLUME_STEP}%)")

    def _action_volume_down(self):
        """Decrease system volume."""
        if self.platform == 'Darwin':
            self._osascript(f'set volume output volume ((output volume of (get volume settings)) - {VOLUME_STEP})')
        else:
            for _ in range(VOLUME_STEP // 2):
                pyautogui.press('volumedown')
        print(f"🔉 Volume down (-{VOLUME_STEP}%)")

    # ------------------------------------------------------------------
    # Media playback
    # ------------------------------------------------------------------
    def _action_play_pause(self):
        """Toggle play/pause."""
        if self.platform == 'Darwin':
            self._osascript('tell application "System Events" to key code 49')  # Space
        else:
            pyautogui.press('playpause')
        print("⏯️  Play/Pause")

    def _action_next_track(self):
        """Skip to next track."""
        if self.platform == 'Darwin':
            self._osascript('tell application "System Events" to key code 124 using command down')
        else:
            pyautogui.press('nexttrack')
        print("⏭️  Next Track")

    def _action_prev_track(self):
        """Go to previous track."""
        if self.platform == 'Darwin':
            self._osascript('tell application "System Events" to key code 123 using command down')
        else:
            pyautogui.press('prevtrack')
        print("⏮️  Previous Track")

    # ------------------------------------------------------------------
    # Brightness
    # ------------------------------------------------------------------
    def _action_brightness_up(self):
        """Increase display brightness."""
        if self.platform == 'Darwin':
            for _ in range(BRIGHTNESS_STEP):
                pyautogui.press('brightnessup')
        else:
            pyautogui.press('brightnessup')
        print(f"🔆 Brightness up (+{BRIGHTNESS_STEP})")

    def _action_brightness_down(self):
        """Decrease display brightness."""
        if self.platform == 'Darwin':
            for _ in range(BRIGHTNESS_STEP):
                pyautogui.press('brightnessdown')
        else:
            pyautogui.press('brightnessdown')
        print(f"🔅 Brightness down (-{BRIGHTNESS_STEP})")

    # ------------------------------------------------------------------
    # Screenshot
    # ------------------------------------------------------------------
    def _action_screenshot(self):
        """Capture a screenshot and save to Desktop."""
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        desktop = os.path.expanduser('~/Desktop')
        filepath = os.path.join(desktop, f'screenshot_{timestamp}.png')

        screenshot = pyautogui.screenshot()
        screenshot.save(filepath)
        print(f"📸 Screenshot saved: {filepath}")

    # ------------------------------------------------------------------
    # Exit
    # ------------------------------------------------------------------
    def _action_exit(self):
        """Request application exit."""
        self._exit_requested = True
        print("👋 Exit requested")

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    @staticmethod
    def _osascript(script: str):
        """Execute an AppleScript command on macOS."""
        try:
            subprocess.run(['osascript', '-e', script], capture_output=True, timeout=5)
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass
