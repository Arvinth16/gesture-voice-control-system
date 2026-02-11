"""
Gesture Recognition Module
Uses MediaPipe Hands to detect hand landmarks in real-time and classify
gestures based on finger positions.

Author: Arvinth Srinivasasekar
"""

import time
import cv2
import numpy as np
import mediapipe as mp

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from config.settings import (
    GESTURE_MAP, CAMERA_INDEX, CAMERA_WIDTH, CAMERA_HEIGHT,
    HAND_DETECTION_CONFIDENCE, HAND_TRACKING_CONFIDENCE,
    GESTURE_COOLDOWN_MS, PINCH_THRESHOLD,
)


class GestureRecogniser:
    """Real-time hand gesture recogniser using MediaPipe."""

    # MediaPipe hand landmark indices
    FINGER_TIPS = [4, 8, 12, 16, 20]       # Thumb, Index, Middle, Ring, Pinky
    FINGER_PIPS = [3, 6, 10, 14, 18]       # PIP joints (one below tips)

    def __init__(self, callback=None):
        """
        Args:
            callback: Function called with (gesture_name, action) when a gesture
                      is recognised. If None, gestures are returned from detect().
        """
        self.callback = callback
        self.last_action_time = 0

        # Initialise MediaPipe Hands
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=HAND_DETECTION_CONFIDENCE,
            min_tracking_confidence=HAND_TRACKING_CONFIDENCE,
        )

    def _get_finger_states(self, landmarks) -> list[bool]:
        """Determine which fingers are raised (True) or folded (False).

        Returns:
            List of 5 booleans: [thumb, index, middle, ring, pinky]
        """
        states = []

        # Thumb: compare x position (left/right depends on handedness)
        thumb_tip = landmarks[self.FINGER_TIPS[0]]
        thumb_pip = landmarks[self.FINGER_PIPS[0]]
        states.append(thumb_tip.x < thumb_pip.x)  # Works for right hand

        # Other fingers: compare y position (lower y = higher on screen = raised)
        for i in range(1, 5):
            tip = landmarks[self.FINGER_TIPS[i]]
            pip = landmarks[self.FINGER_PIPS[i]]
            states.append(tip.y < pip.y)

        return states

    def _detect_pinch(self, landmarks) -> bool:
        """Detect pinch gesture by measuring thumb-index fingertip distance."""
        thumb_tip = landmarks[self.FINGER_TIPS[0]]
        index_tip = landmarks[self.FINGER_TIPS[1]]
        distance = np.sqrt(
            (thumb_tip.x - index_tip.x) ** 2 +
            (thumb_tip.y - index_tip.y) ** 2
        )
        return distance < PINCH_THRESHOLD

    def classify_gesture(self, landmarks) -> tuple[str, str] | None:
        """Classify hand landmarks into a named gesture.

        Returns:
            (gesture_name, action_name) or None if unrecognised.
        """
        # Check pinch first (special case)
        if self._detect_pinch(landmarks):
            return ('pinch', GESTURE_MAP['pinch']['action'])

        # Check finger-state-based gestures
        finger_states = self._get_finger_states(landmarks)

        for gesture_name, gesture_def in GESTURE_MAP.items():
            if gesture_def['fingers'] is None:
                continue  # Skip special gestures like pinch
            if finger_states == gesture_def['fingers']:
                return (gesture_name, gesture_def['action'])

        return None

    def process_frame(self, frame) -> tuple:
        """Process a single video frame for hand gesture detection.

        Args:
            frame: BGR image from OpenCV

        Returns:
            (annotated_frame, gesture_name, action) — gesture_name and action
            may be None if no gesture is detected or cooldown is active.
        """
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb)

        gesture_name = None
        action = None

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Draw hand skeleton
                self.mp_drawing.draw_landmarks(
                    frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS,
                    self.mp_drawing.DrawingSpec(color=(59, 130, 246), thickness=2, circle_radius=3),
                    self.mp_drawing.DrawingSpec(color=(139, 92, 246), thickness=2),
                )

                # Classify gesture
                result = self.classify_gesture(hand_landmarks.landmark)
                if result:
                    now = time.time() * 1000
                    if now - self.last_action_time > GESTURE_COOLDOWN_MS:
                        gesture_name, action = result
                        self.last_action_time = now

                        if self.callback:
                            self.callback(gesture_name, action)

        return frame, gesture_name, action

    def release(self):
        """Release MediaPipe resources."""
        self.hands.close()


def run_standalone():
    """Run gesture recognition as a standalone module for testing."""
    recogniser = GestureRecogniser()
    cap = cv2.VideoCapture(CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)

    print("🖐️  Gesture Recognition — Press 'q' to quit")

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)  # Mirror
        frame, gesture, action = recogniser.process_frame(frame)

        if gesture:
            cv2.putText(frame, f'{gesture} -> {action}', (10, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        cv2.imshow('Gesture Recognition', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    recogniser.release()


if __name__ == '__main__':
    run_standalone()
