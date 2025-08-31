import cv2
import mediapipe as mp
import pyautogui

cap = cv2.VideoCapture(0)
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

screen_w, screen_h = pyautogui.size()

from collections import deque

# For smoothing y positions
smooth_queue_y1 = deque(maxlen=5)
smooth_queue_y2 = deque(maxlen=5)

import time

# Click gesture state
click_hold_frames = 0
CLICK_HOLD_THRESHOLD = 5  # number of frames fingers must be close
last_click_time = 0
CLICK_COOLDOWN = 0.5  # seconds

while True:
    global prev_y1, prev_y2
    ret, frame = cap.read()
    if not ret:
        break
    frame = cv2.flip(frame, 1)
    h, w, c = frame.shape
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb_frame)

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            # Index finger tip is landmark 8, middle finger tip is 12
            x1 = int(hand_landmarks.landmark[8].x * w)
            y1 = int(hand_landmarks.landmark[8].y * h)
            x2 = int(hand_landmarks.landmark[12].x * w)
            y2 = int(hand_landmarks.landmark[12].y * h)

            # Move mouse
            screen_x = int(hand_landmarks.landmark[8].x * screen_w)
            screen_y = int(hand_landmarks.landmark[8].y * screen_h)
            pyautogui.moveTo(screen_x, screen_y)

            # Finger state detection
            def finger_up(lm, tip, pip):
                return lm.landmark[tip].y < lm.landmark[pip].y

            index_up = finger_up(hand_landmarks, 8, 6)
            middle_up = finger_up(hand_landmarks, 12, 10)

            # Improved click: require gesture to be held and add cooldown
            if abs(x1 - x2) < 40 and abs(y1 - y2) < 40:
                click_hold_frames += 1
                if click_hold_frames >= CLICK_HOLD_THRESHOLD:
                    now = time.time()
                    if now - last_click_time > CLICK_COOLDOWN:
                        pyautogui.click()
                        last_click_time = now
                        cv2.putText(frame, 'Click', (x1, y1-30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)
            else:
                click_hold_frames = 0

            # Scroll gesture: only index or only middle finger up
            # Use y-movement of the finger to scroll
            if index_up and not middle_up:
                # Smooth y1
                smooth_queue_y1.append(y1)
                avg_y1 = sum(smooth_queue_y1) / len(smooth_queue_y1)
                if 'prev_y1' in globals():
                    dy = avg_y1 - prev_y1
                    # Scale and threshold for better control
                    scroll_amount = int(-dy / 2)  # adjust divisor for sensitivity
                    if abs(scroll_amount) > 0:
                        pyautogui.scroll(scroll_amount)
                        cv2.putText(frame, f'Scroll {scroll_amount}', (x1, y1-60), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,0,0), 2)
                prev_y1 = avg_y1
            elif middle_up and not index_up:
                # Smooth y2
                smooth_queue_y2.append(y2)
                avg_y2 = sum(smooth_queue_y2) / len(smooth_queue_y2)
                if 'prev_y2' in globals():
                    dy = avg_y2 - prev_y2
                    scroll_amount = int(-dy / 2)
                    if abs(scroll_amount) > 0:
                        pyautogui.scroll(scroll_amount)
                        cv2.putText(frame, f'Scroll {scroll_amount}', (x2, y2-60), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,0,0), 2)
                prev_y2 = avg_y2
            else:
                if 'prev_y1' in globals():
                    del prev_y1
                if 'prev_y2' in globals():
                    del prev_y2
                smooth_queue_y1.clear()
                smooth_queue_y2.clear()

    cv2.imshow('Hand Gesture Cursor Control', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
