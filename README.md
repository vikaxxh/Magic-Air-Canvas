# Magic Air Canvas — Virtual Canvas Studio

**Magic Air Canvas** is a production-grade, modular Computer Vision application built with **OpenCV** and **MediaPipe Hand Landmarker**. It provides a futuristic, interactive air-drawing experience with dual-hand gesture controls, dynamic state-driven HUD controls, signal-stabilized fingertip tracking, and multi-layer canvas rendering.

---

## Key Features

- **Dual-Hand Gesture Control**:
  - **Left Hand (Global Controller)**: 2-finger horizontal swipe gesture to toggle modes.
  - **Right Hand (Drawing Engine)**: Air-drawing, canvas wiping, color/tool selection, and eraser controls.
- **Jitter-Free Signal Filtering (1-Euro Filter)**: Adaptive signal filtering eliminates fingertip micro-tremors during fine movements while offering zero-lag tracking during rapid hand movement.
- **Multi-Frame Gesture Debouncing**: Temporal voting buffer eliminates gesture classification chatter and accidental state toggles.
- **Futuristic Cyberpunk HUD & Reticle**:
  - Top navigation bar with dynamic rounded buttons.
  - Rotating target tick marks, laser dot pointer, and live coordinate HUD data tag.
  - Animated HUD toast notifications for mode switches and canvas resets.
- **Dual Operating Modes**:
  - **MODE A (Canvas Setup & Wiping)**: Paint or erase custom canvas regions using hand gestures.
  - **MODE B (Air Drawing)**: High-precision air drawing constrained strictly within the defined canvas region.
- **Hand Occlusion Inpainting**:
  - **`GHOST`**: Blend 75% canvas background + 25% live hand video feed.
  - **`HIDE`**: Inpaint and conceal the physical hand underneath the canvas layer.
  - **`NORMAL`**: Standard camera overlay.
- **Brush & Tool Management**: Neon colors (Cyan, Magenta, Yellow, Green), multiple brush thickness sizes (S/M/L), eraser mode, outline toggle, and canvas clear/color background modes.

---

## Architecture & Module Overview

```
magic Air Canvas/
├── main.py          # Application entry point & main tracking/rendering loop
├── hud.py           # Futuristic HUD bar, Cyberpunk reticle, toasts, and button interactions
├── gestures.py      # MediaPipe HandLandmarker initialization & 3D gesture classifier
├── filters.py       # 1-Euro Filter signal stabilization & GestureDebouncer
├── utils.py         # OpenCV geometry and UI rendering utilities
├── requirements.txt # Project dependencies
└── hand_landmarker.task  # MediaPipe Hand Landmarker model file
```

### Module Breakdown

| Module | Description |
| :--- | :--- |
| **`main.py`** | Main entry point that captures camera input, coordinates MediaPipe detection, updates filters/gestures, handles keybindings, and renders multi-layer canvas output. |
| **`hud.py`** | Renders the top HUD header, Cyberpunk reticle at fingertip coordinates, animated toast banners, and checks HUD button click intersections. |
| **`gestures.py`** | Manages MediaPipe `HandLandmarker` setup (with auto-download fallback) and classifies 3D joint straightness and Euclidean distance ratios (`OPEN_PALM`, `FIST`, `INDEX_EXTENDED`, `TWO_FINGERS_EXTENDED`). |
| **`filters.py`** | Contains `OneEuroFilter` for smooth fingertip tracking and `GestureDebouncer` for multi-frame temporal voting. |
| **`utils.py`** | Helper math and rendering utilities (`get_landmark_coords`, `draw_rounded_rect`, `put_text_centered`). |

---

## Installation

### 1. Prerequisites
- Python 3.10+
- Webcam feed

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

*Required packages:*
- `opencv-python`
- `mediapipe`
- `numpy`

---

## How to Run

Launch the application via `main.py`:

```bash
python main.py
```

*Note: On first run, `gestures.py` will automatically download `hand_landmarker.task` if it is not present in the directory.*

---

## Interactive Controls & Shortcuts

### **Gesture Controls**
- **Swipe (Left Hand, 2 Fingers Extended)**: Horizontal swipe to toggle between **MODE A (Canvas Setup)** and **MODE B (Air Drawing)**.
- **Open Palm (Right Hand)**: Paint/expand canvas area (Mode A).
- **Fist (Right Hand)**: Erase canvas mask (Mode A) or erase drawn ink (Mode B).
- **Index Finger Extended (Right Hand)**: High-precision air drawing or HUD button hovering (Mode B).

### **Keyboard Hotkeys**
- **`b`**: Re-capture static background frame for clear background substitution.
- **`m` / `t` / `Tab`**: Toggle active mode between **MODE A** and **MODE B**.
- **`h`**: Cycle hand occlusion modes (**`GHOST`** $\rightarrow$ **`HIDE`** $\rightarrow$ **`NORMAL`**).
- **`q` / `ESC`**: Exit application cleanly.

---

## License

MIT License.

---

## Owner & Philosophy

- **Owner**: Vikash
- **Thought**: One commit at a time 😊
