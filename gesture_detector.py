import cv2
import mediapipe as mp

def detect_gesture_once():
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        return "camera_not_found"

    mp_hands = mp.solutions.hands

    with mp_hands.Hands(
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7
    ) as hands:

        success, frame = cap.read()
        cap.release()

        if not success:
            return "none"

        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)

        if result.multi_hand_landmarks:
            hand = result.multi_hand_landmarks[0]

            wrist_x = hand.landmark[0].x
            index_tip_y = hand.landmark[8].y
            index_mcp_y = hand.landmark[5].y

            if index_tip_y < index_mcp_y:
                if wrist_x < 0.4:
                    return "left"
                elif wrist_x > 0.6:
                    return "right"
                else:
                    return "start"
            else:
                return "brake"

    return "none"