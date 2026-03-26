import cv2
import mediapipe as mp
import os
import numpy as np

# Ask user for gesture label
gesture_name = input("Enter gesture name (e.g., Hello, Thanks, Yes, How, Are, Fine, Am, Good, Bad): ").capitalize()
save_dir = f"../data/raw/{gesture_name}"

os.makedirs(save_dir, exist_ok=True)

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(static_image_mode=False, max_num_hands=2)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)
count = 0

print(f"\n📸 Capturing samples for '{gesture_name}'... Press 'q' to stop.\n")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            landmarks = []
            for lm in hand_landmarks.landmark:
                landmarks.extend([lm.x, lm.y, lm.z])

            np.save(os.path.join(save_dir, f"{gesture_name}_{count}.npy"), np.array(landmarks))
            count += 1

    cv2.putText(frame, f"Samples: {count}", (10, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.imshow("Capture Gestures", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print(f"\n✅ Saved {count} samples in {save_dir}")
