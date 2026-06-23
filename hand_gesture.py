"""Browser hand-gesture settings for the Streamlit racing game.

This module is deployment-safe. It does not open a server webcam; the webcam
is handled in the visitor's browser by MediaPipe JavaScript inside app.py.
"""

MEDIAPIPE_CAMERA_UTILS_URL = "https://cdn.jsdelivr.net/npm/@mediapipe/camera_utils/camera_utils.js"
MEDIAPIPE_HANDS_URL = "https://cdn.jsdelivr.net/npm/@mediapipe/hands/hands.js"
MEDIAPIPE_HANDS_ASSET_BASE = "https://cdn.jsdelivr.net/npm/@mediapipe/hands/"

HAND_OPTIONS = {
    "maxNumHands": 1,
    "modelComplexity": 0,
    "minDetectionConfidence": 0.55,
    "minTrackingConfidence": 0.5,
}

CAMERA_OPTIONS = {
    "width": 192,
    "height": 144,
}
