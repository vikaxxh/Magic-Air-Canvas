import os
import urllib.request
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

MODEL_PATH = 'hand_landmarker.task'
if not os.path.exists(MODEL_PATH):
    print(f'[INFO] Downloading MediaPipe Hand Landmarker model to {MODEL_PATH}...')
    url = 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task'
    urllib.request.urlretrieve(url, MODEL_PATH)
    print('[INFO] Download complete.')

base_options = python.BaseOptions(model_asset_path=MODEL_PATH)
options = vision.HandLandmarkerOptions(
    base_options=base_options,
    num_hands=2,
    min_hand_detection_confidence=0.55,
    min_hand_presence_confidence=0.55,
    min_tracking_confidence=0.55
)
detector = vision.HandLandmarker.create_from_options(options)

def classify_gesture(landmarks):
    if not landmarks or len(landmarks) < 21:
        return 'NONE'
    w = np.array([landmarks[0].x, landmarks[0].y, landmarks[0].z])

    def is_extended(mcp_idx, pip_idx, tip_idx):
        mcp = np.array([landmarks[mcp_idx].x, landmarks[mcp_idx].y, landmarks[mcp_idx].z])
        pip = np.array([landmarks[pip_idx].x, landmarks[pip_idx].y, landmarks[pip_idx].z])
        tip = np.array([landmarks[tip_idx].x, landmarks[tip_idx].y, landmarks[tip_idx].z])
        dist_tip = np.linalg.norm(tip - w)
        dist_pip = np.linalg.norm(pip - w)
        ratio = dist_tip / (dist_pip + 1e-06)
        v1 = pip - mcp
        v2 = tip - pip
        norm1 = np.linalg.norm(v1)
        norm2 = np.linalg.norm(v2)
        cos_sim = np.dot(v1, v2) / (norm1 * norm2 + 1e-06) if norm1 > 1e-06 and norm2 > 1e-06 else 0.0
        return ratio > 1.05 and cos_sim > 0.55

    index_ext = is_extended(5, 6, 8)
    middle_ext = is_extended(9, 10, 12)
    ring_ext = is_extended(13, 14, 16)
    pinky_ext = is_extended(17, 18, 20)

    if index_ext and middle_ext and ring_ext and pinky_ext:
        return 'OPEN_PALM'
    elif not index_ext and not middle_ext and not ring_ext and not pinky_ext:
        return 'FIST'
    elif index_ext and not middle_ext and not ring_ext and not pinky_ext:
        return 'INDEX_EXTENDED'
    elif index_ext and middle_ext and not ring_ext and not pinky_ext:
        return 'TWO_FINGERS_EXTENDED'
    return 'NONE'
