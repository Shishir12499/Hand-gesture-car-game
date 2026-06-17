import time


def _extended_fingers(landmarks):
    fingers = []
    finger_joints = (
        (8, 6),   # index
        (12, 10), # middle
        (16, 14), # ring
        (20, 18), # pinky
    )

    for tip_id, pip_id in finger_joints:
        fingers.append(landmarks[tip_id].y < landmarks[pip_id].y)

    return fingers


def _classify_hand_landmarks(hand_landmarks):
    landmarks = hand_landmarks.landmark
    extended = _extended_fingers(landmarks)

    if not any(extended):
        return "brake"

    hand_center_x = sum(point.x for point in landmarks) / len(landmarks)

    if hand_center_x < 0.4:
        return "left"
    if hand_center_x > 0.6:
        return "right"

    index_tip = landmarks[8]
    index_mcp = landmarks[5]
    horizontal_delta = index_tip.x - index_mcp.x

    if abs(horizontal_delta) > 0.12:
        return "right" if horizontal_delta > 0 else "left"

    return "none"


def detect_gesture_once(camera_index=0, timeout_seconds=5):
    """Capture one webcam gesture using the MediaPipe Hands model."""
    try:
        import cv2
        import mediapipe as mp
    except ImportError as exc:
        return f"missing_dependency: {exc.name}"

    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        return "camera_unavailable"

    mp_hands = mp.solutions.hands
    deadline = time.time() + timeout_seconds

    try:
        with mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.6,
            min_tracking_confidence=0.5,
        ) as hands:
            while time.time() < deadline:
                ok, frame = cap.read()
                if not ok:
                    continue

                frame = cv2.flip(frame, 1)
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = hands.process(rgb_frame)

                if results.multi_hand_landmarks:
                    return _classify_hand_landmarks(results.multi_hand_landmarks[0])

        return "no_hand_detected"
    finally:
        cap.release()
