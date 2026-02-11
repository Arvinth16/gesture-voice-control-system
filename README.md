# 🖐️ Gesture & Voice Control System

A real-time system that recognises hand gestures and voice commands to control desktop actions — volume, media playback, brightness, and OS-level shortcuts.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![MediaPipe](https://img.shields.io/badge/MediaPipe-Latest-green?logo=google)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8+-red?logo=opencv)
![License](https://img.shields.io/badge/License-MIT-yellow)

## Overview

This project combines computer vision and speech recognition to create a touchless controller for desktop applications. It was developed as a final-year B.Tech project at VIT (Vellore Institute of Technology).

**Key capabilities:**
- **Hand Gesture Recognition** — Detects and classifies 8 gestures using MediaPipe Hands with custom finger-counting logic
- **Voice Commands** — Processes natural language commands for system control
- **Dual-mode Operation** — Use gestures and voice simultaneously or independently
- **Real-time Performance** — 30+ FPS gesture recognition with <500ms voice latency

## Project Structure

```
gesture-voice-control-system/
├── src/
│   ├── main.py                 # Combined controller entrypoint
│   ├── gesture_recognition.py  # Hand gesture detection and classification
│   ├── voice_recognition.py    # Speech-to-command processor
│   └── controller.py           # System control actions (volume, media, etc.)
├── config/
│   └── settings.py             # Gesture mappings and configurations
├── requirements.txt
└── README.md
```

## Supported Gestures

| Gesture | Action | Description |
|---------|--------|-------------|
| ✊ Fist | Pause/Play | All fingers closed |
| ☝️ One finger | Volume Up | Index finger raised |
| ✌️ Two fingers | Volume Down | Index + middle raised |
| 🤟 Three fingers | Next Track | Index + middle + ring raised |
| 🖐️ Open palm | Previous Track | All five fingers open |
| 👍 Thumbs up | Brightness Up | Only thumb extended |
| 🤙 Pinch | Screenshot | Thumb + index pinch |
| 👋 Wave | Exit | Side-to-side palm motion |

## Voice Commands

- `"volume up"` / `"volume down"` — Adjust system volume
- `"play"` / `"pause"` / `"stop"` — Media playback control
- `"next"` / `"previous"` — Track navigation
- `"screenshot"` — Capture screen
- `"brightness up"` / `"brightness down"` — Display brightness
- `"exit"` / `"quit"` — Close the application

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Controller
```bash
python src/main.py
```

### 3. Options
```bash
python src/main.py --mode gesture    # Gesture-only mode
python src/main.py --mode voice      # Voice-only mode
python src/main.py --mode both       # Combined mode (default)
```

## How It Works

```mermaid
graph LR
    A[Camera Feed] --> B[MediaPipe Hands]
    B --> C[Landmark Extraction]
    C --> D[Finger State Logic]
    D --> E[Gesture Classification]
    E --> F[System Action]
    
    G[Microphone] --> H[SpeechRecognition]
    H --> I[Command Parser]
    I --> F
```

1. **Gesture Pipeline**: Webcam → MediaPipe hand landmark detection → finger state analysis (up/down for each finger) → gesture classification → mapped system action
2. **Voice Pipeline**: Microphone → Google Speech Recognition → keyword matching → mapped system action

## Technologies

Python · OpenCV · MediaPipe · SpeechRecognition · PyAutoGUI · pycaw (Windows) / osascript (macOS)

## License

MIT License
