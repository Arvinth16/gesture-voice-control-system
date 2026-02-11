"""
Gesture & Voice Control System — Main Entrypoint
Combines hand gesture recognition and voice commands to control
desktop actions (volume, media, brightness, screenshots).

Usage:
    python src/main.py               # Both gesture + voice (default)
    python src/main.py --mode gesture # Gesture only
    python src/main.py --mode voice   # Voice only

Author: Arvinth Srinivasasekar
"""

import argparse
import sys
import os
import cv2

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from config.settings import CAMERA_INDEX, CAMERA_WIDTH, CAMERA_HEIGHT, FPS_DISPLAY
from src.gesture_recognition import GestureRecogniser
from src.voice_recognition import VoiceRecogniser
from src.controller import SystemController


def main():
    parser = argparse.ArgumentParser(description='Gesture & Voice Control System')
    parser.add_argument(
        '--mode', choices=['gesture', 'voice', 'both'], default='both',
        help='Control mode: gesture, voice, or both (default: both)'
    )
    args = parser.parse_args()

    # Initialise system controller
    controller = SystemController()

    def on_action(source: str, label: str, action: str):
        """Unified callback for gesture and voice events."""
        print(f"  [{source}] {label} → {action}")
        controller.execute(action)

    # --- Voice recognition ---
    voice_recogniser = None
    if args.mode in ('voice', 'both'):
        voice_recogniser = VoiceRecogniser(
            callback=lambda text, action: on_action('VOICE', text, action)
        )
        voice_recogniser.start()

    # --- Gesture recognition ---
    gesture_recogniser = None
    cap = None
    if args.mode in ('gesture', 'both'):
        gesture_recogniser = GestureRecogniser()
        cap = cv2.VideoCapture(CAMERA_INDEX)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)

    # --- Main header ---
    print("\n" + "=" * 50)
    print("  🖐️🎤 GESTURE & VOICE CONTROL SYSTEM")
    print(f"  Mode: {args.mode.upper()}")
    print("=" * 50)
    print("  Press 'q' to quit (gesture mode)")
    print("  Say 'exit' to quit (voice mode)")
    print("=" * 50 + "\n")

    # --- Main loop ---
    try:
        if cap:
            # Gesture mode (with optional voice in background)
            while cap.isOpened() and not controller.should_exit:
                ret, frame = cap.read()
                if not ret:
                    break

                frame = cv2.flip(frame, 1)  # Mirror for natural interaction
                frame, gesture_name, action = gesture_recogniser.process_frame(frame)

                if gesture_name and action:
                    on_action('GESTURE', gesture_name, action)

                    # Show gesture label on frame
                    cv2.putText(
                        frame, f'{gesture_name}: {action}', (10, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 0), 2,
                    )

                # FPS counter
                if FPS_DISPLAY:
                    cv2.putText(
                        frame, f'Mode: {args.mode}', (10, CAMERA_HEIGHT - 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1,
                    )

                cv2.imshow('Gesture & Voice Control', frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
        else:
            # Voice-only mode — wait for exit
            print("🎤 Voice-only mode active. Say 'exit' to quit.")
            while not controller.should_exit:
                import time
                time.sleep(0.1)

    except KeyboardInterrupt:
        print("\n\n⚡ Interrupted by user")

    finally:
        # Cleanup
        if cap:
            cap.release()
            cv2.destroyAllWindows()
        if gesture_recogniser:
            gesture_recogniser.release()
        if voice_recogniser:
            voice_recogniser.stop()

        print("\n👋 Goodbye!")


if __name__ == '__main__':
    main()
