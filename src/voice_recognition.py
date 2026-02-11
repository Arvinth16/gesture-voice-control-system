"""
Voice Recognition Module
Listens for voice commands using the SpeechRecognition library and maps
spoken phrases to control actions.

Author: Arvinth Srinivasasekar
"""

import threading
import speech_recognition as sr

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from config.settings import (
    VOICE_COMMANDS, VOICE_ENERGY_THRESHOLD,
    VOICE_PAUSE_THRESHOLD, VOICE_LANGUAGE,
)


class VoiceRecogniser:
    """Threaded voice command recogniser using Google Speech API."""

    def __init__(self, callback=None):
        """
        Args:
            callback: Function called with (spoken_text, action) when a
                      valid command is recognised.
        """
        self.callback = callback
        self.running = False
        self._thread = None

        # Initialise recogniser and microphone
        self.recogniser = sr.Recognizer()
        self.recogniser.energy_threshold = VOICE_ENERGY_THRESHOLD
        self.recogniser.pause_threshold = VOICE_PAUSE_THRESHOLD
        self.microphone = sr.Microphone()

        # Calibrate for ambient noise
        print("🎤 Calibrating microphone... (stay quiet for 2 seconds)")
        with self.microphone as source:
            self.recogniser.adjust_for_ambient_noise(source, duration=2)
        print("✅ Microphone calibrated")

    def _match_command(self, text: str) -> str | None:
        """Match spoken text to a registered voice command.

        Args:
            text: Lower-cased transcribed text

        Returns:
            Action name string or None if no match.
        """
        text = text.lower().strip()

        # Exact match first
        if text in VOICE_COMMANDS:
            return VOICE_COMMANDS[text]

        # Partial match — check if any command keyword is in the spoken text
        for phrase, action in VOICE_COMMANDS.items():
            if phrase in text:
                return action

        return None

    def _listen_loop(self):
        """Continuous listening loop (runs in background thread)."""
        print("🎤 Voice recognition active — say a command")

        while self.running:
            try:
                with self.microphone as source:
                    audio = self.recogniser.listen(source, timeout=5, phrase_time_limit=5)

                # Transcribe using Google Speech API
                text = self.recogniser.recognize_google(audio, language=VOICE_LANGUAGE)
                print(f"  🗣️  Heard: \"{text}\"")

                # Match to a command
                action = self._match_command(text)
                if action:
                    print(f"  ✅ Command: {action}")
                    if self.callback:
                        self.callback(text, action)
                else:
                    print(f"  ❌ Unrecognised command")

            except sr.WaitTimeoutError:
                pass  # No speech detected within timeout
            except sr.UnknownValueError:
                pass  # Speech was unintelligible
            except sr.RequestError as e:
                print(f"  ⚠️  Speech API error: {e}")

    def start(self):
        """Start listening in a background thread."""
        if self.running:
            return
        self.running = True
        self._thread = threading.Thread(target=self._listen_loop, daemon=True)
        self._thread.start()

    def stop(self):
        """Stop the listening thread."""
        self.running = False
        if self._thread:
            self._thread.join(timeout=3)
            self._thread = None
        print("🎤 Voice recognition stopped")

    def listen_once(self) -> tuple[str, str] | None:
        """Listen for a single command (blocking).

        Returns:
            (spoken_text, action) or None if unrecognised.
        """
        try:
            with self.microphone as source:
                print("🎤 Listening...")
                audio = self.recogniser.listen(source, timeout=10)

            text = self.recogniser.recognize_google(audio, language=VOICE_LANGUAGE)
            print(f"  🗣️  Heard: \"{text}\"")

            action = self._match_command(text)
            if action:
                return (text, action)

        except (sr.WaitTimeoutError, sr.UnknownValueError, sr.RequestError):
            pass

        return None


def run_standalone():
    """Run voice recognition as a standalone module for testing."""
    def on_command(text, action):
        print(f"  → Would execute: {action}")
        if action == 'exit':
            recogniser.stop()

    recogniser = VoiceRecogniser(callback=on_command)
    recogniser.start()

    try:
        input("Press Enter to stop...\n")
    except KeyboardInterrupt:
        pass
    finally:
        recogniser.stop()


if __name__ == '__main__':
    run_standalone()
