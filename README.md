# Gesture Car Racing Game

A Streamlit car racing game controlled by buttons or one-shot webcam hand gestures.

## Run

```powershell
pip install -r requirements.txt
streamlit run app.py
```

## Gesture Model

The app uses the MediaPipe Hands model in `gesture_detector.py`.

- Move an open hand to the left side of the camera view for `left`.
- Move an open hand to the right side of the camera view for `right`.
- Make a fist for `brake`.
