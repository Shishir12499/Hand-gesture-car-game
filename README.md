# Gesture Car Racing Game

A deployable Streamlit car racing game with browser-based MediaPipe hand gestures.

## Run

```powershell
pip install -r requirements.txt
streamlit run app.py
```

## Streamlit Cloud

Use `app.py` as the app entry point.

The webcam runs in the visitor's browser through MediaPipe JavaScript, so it works after deployment without `cv2.VideoCapture(0)`.

## Gesture Controls

- Move an open hand to the left side of the camera view for `left`.
- Move an open hand to the right side of the camera view for `right`.
- Make a fist for `brake`.
