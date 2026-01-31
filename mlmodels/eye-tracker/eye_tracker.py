import cv2
import mediapipe as mp
import numpy as np
import time

# ---------- MediaPipe setup ----------
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    static_image_mode=False,
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5,
)
mp_draw = mp.solutions.drawing_utils

# ---------- Webcam ----------
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():
    raise RuntimeError("❌ Cannot access webcam")

print("✅ Eye Tracker started. Press ESC to exit.")

# ---------- Utility functions ----------
LEFT_EYE_IDX = [33, 160, 158, 133, 153, 144]
RIGHT_EYE_IDX = [362, 385, 387, 263, 373, 380]

def eye_aspect_ratio(landmarks, eye_idx, w, h):
    pts = [(int(landmarks[i].x * w), int(landmarks[i].y * h)) for i in eye_idx]
    A = np.linalg.norm(np.array(pts[1]) - np.array(pts[5]))
    B = np.linalg.norm(np.array(pts[2]) - np.array(pts[4]))
    C = np.linalg.norm(np.array(pts[0]) - np.array(pts[3]))
    return (A + B) / (2.0 * C)

# ---------- Main loop ----------
blink_count = 0
blink_threshold = 0.23
eye_closed_frames = 0

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = face_mesh.process(rgb)

    if results.multi_face_landmarks:
        landmarks = results.multi_face_landmarks[0].landmark

        left_ear = eye_aspect_ratio(landmarks, LEFT_EYE_IDX, w, h)
        right_ear = eye_aspect_ratio(landmarks, RIGHT_EYE_IDX, w, h)
        ear = (left_ear + right_ear) / 2.0

        if ear < blink_threshold:
            eye_closed_frames += 1
        else:
            if eye_closed_frames > 2:
                blink_count += 1
            eye_closed_frames = 0

        # Draw face mesh (lightweight)
        mp_draw.draw_landmarks(
            frame,
            results.multi_face_landmarks[0],
            mp_face_mesh.FACEMESH_CONTOURS,
            mp_draw.DrawingSpec(color=(0, 255, 0), thickness=1, circle_radius=1),
            mp_draw.DrawingSpec(color=(0, 255, 0), thickness=1),
        )

        # UI overlay
        status = "Focused" if ear > blink_threshold else "Blinking"
        cv2.putText(frame, f"EAR: {ear:.2f}", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, f"Blinks: {blink_count}", (20, 70),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, f"Status: {status}", (20, 100),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

    cv2.imshow("DrishtiKosh Eye Tracker Demo", frame)

    if cv2.waitKey(1) & 0xFF == 27:  # ESC
        break

    time.sleep(0.01)  # CPU control

# ---------- Cleanup ----------
cap.release()
cv2.destroyAllWindows()
face_mesh.close()
print("👋 Eye Tracker stopped.")
