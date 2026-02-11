"""
Configuration: Gesture mappings, voice commands, and application settings.

Author: Arvinth Srinivasasekar
"""

# ---------------------------------------------------------------------------
# Gesture Definitions
# ---------------------------------------------------------------------------
# Each gesture is defined by the state of five fingers: [thumb, index, middle, ring, pinky]
# True = finger up, False = finger down

GESTURE_MAP = {
    'fist':         {'fingers': [False, False, False, False, False], 'action': 'play_pause'},
    'one_finger':   {'fingers': [False, True,  False, False, False], 'action': 'volume_up'},
    'two_fingers':  {'fingers': [False, True,  True,  False, False], 'action': 'volume_down'},
    'three_fingers':{'fingers': [False, True,  True,  True,  False], 'action': 'next_track'},
    'open_palm':    {'fingers': [True,  True,  True,  True,  True],  'action': 'prev_track'},
    'thumbs_up':    {'fingers': [True,  False, False, False, False], 'action': 'brightness_up'},
    'pinch':        {'fingers': None, 'action': 'screenshot'},  # Special detection
}

# ---------------------------------------------------------------------------
# Voice Command Mappings
# ---------------------------------------------------------------------------
VOICE_COMMANDS = {
    'volume up':       'volume_up',
    'louder':          'volume_up',
    'volume down':     'volume_down',
    'softer':          'volume_down',
    'quieter':         'volume_down',
    'play':            'play_pause',
    'pause':           'play_pause',
    'stop':            'play_pause',
    'next':            'next_track',
    'next track':      'next_track',
    'skip':            'next_track',
    'previous':        'prev_track',
    'previous track':  'prev_track',
    'back':            'prev_track',
    'screenshot':      'screenshot',
    'capture':         'screenshot',
    'brightness up':   'brightness_up',
    'brighter':        'brightness_up',
    'brightness down': 'brightness_down',
    'dimmer':          'brightness_down',
    'exit':            'exit',
    'quit':            'exit',
    'close':           'exit',
}

# ---------------------------------------------------------------------------
# Application Settings
# ---------------------------------------------------------------------------
CAMERA_INDEX = 0
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
FPS_DISPLAY = True

# Gesture detection thresholds
GESTURE_COOLDOWN_MS = 500           # Min ms between gesture actions
HAND_DETECTION_CONFIDENCE = 0.7
HAND_TRACKING_CONFIDENCE = 0.5
PINCH_THRESHOLD = 0.05             # Distance threshold for pinch gesture

# Voice recognition
VOICE_ENERGY_THRESHOLD = 300
VOICE_PAUSE_THRESHOLD = 0.8        # Seconds of silence to end phrase
VOICE_LANGUAGE = 'en-US'

# Volume step (percentage)
VOLUME_STEP = 10
BRIGHTNESS_STEP = 10
