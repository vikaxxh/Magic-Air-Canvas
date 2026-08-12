# Magic Air Canvas 🎨✨

**Magic Air Canvas** is a high-performance, real-time virtual air-drawing application built with Python, OpenCV, and MediaPipe. Powered by advanced hand tracking, gesture classification heuristics, dynamic signal filtering, and a custom Cyberpunk-themed Heads-Up Display (HUD), Magic Air Canvas allows users to carve out custom canvas masks in physical space and draw smoothly in mid-air using touchless hand gestures.

---

## 🌟 Key Features

### 🔄 Dual-Mode Interaction System
- **Mode A: Canvas Setup (Mask Carving)**
  - **Open Palm Gesture**: Intuitively paint and extend custom active canvas regions in 3D space.
  - **Fist Gesture**: Mask eraser to trim and re-shape active canvas regions.
  - Define custom bounds on your webcam feed or static background where air-drawing will be permitted.
- **Mode B: Air Drawing Studio**
  - **Index Finger Extended**: Draw smooth, continuous air strokes inside the active canvas area.
  - **Fist Gesture**: Quick-erase drawn ink strokes using palm location.
  - Real-time mid-air stroke interpolation preventing gaps during rapid fingertip movements.

---

### ⚡ Signal Processing & Motion Smoothing
- **1-Euro Filter Stabilization**: Integrates zero-lag dynamic cutoff signal filtering to eliminate high-frequency fingertip jitter while remaining ultra-responsive during fast gestures.
- **Multi-Frame Gesture Debouncer**: Uses a temporal sliding-window history buffer (4 frames) to prevent gesture classification chatter and eliminate unwanted mode/tool toggles.
- **Geometric 3D Gesture Classifier**: Utilizes joint straightness cosine similarity and 3D Euclidean distance ratios relative to the wrist landmark for robust hand orientation classification.

---

### 🖥️ Interactive Cyberpunk HUD & Touch Controls
- **Translucent Top Control Header**: Displays active modes, system stats, and interactive control buttons.
- **Fingertip Touch UI**: Hover over HUD buttons with your index finger or open palm in the top header zone (`y ≤ 85px`) to trigger button actions:
  - **Mode Toggle**: Seamlessly switch between *Canvas Setup (Mode A)* and *Air Drawing (Mode B)*.
  - **Background Styles**: Toggle between `CLEAR_BG` (live camera feed or auto-captured background) and `COLOR_BG` (solid canvas theme).
  - **Neon Canvas Outline**: Toggle white/cyan outline boundaries around active canvas masks.
  - **Mask Reset**: Clear all canvas setup masks with a single tap.
  - **Color Palette Picker**: Select neon ink colors: Cyan (`#00FFFF`), Magenta (`#FF00FF`), Yellow (`#FFFF00`), and Green (`#00FF00`).
  - **Brush Sizes**: Choose stroke thickness between Small (`4px`), Medium (`8px`), and Large (`14px`).
  - **Air Eraser Tool**: Switch fingertip action to ink erasing.
  - **Clear Ink Canvas**: Instantly wipe ink strokes without modifying the underlying canvas setup.
- **Animated Reticle Pointer**: Custom Cyberpunk rotating crosshair following the index fingertip with live coordinate telemetry `(X, Y)` and brush specs.
- **HUD Toast Notifications**: Fading animated banner alerts for feedback on mode switches, clears, and settings changes.

---

### 🖐️ Hand Occlusion & Transparency Modes
- **Convex Hull Hand Detection**: Dynamic morphologically dilated hand boundary detection.
- **Three Occlusion Modes**:
  - **`GHOST`**: Blends hand into background canvas with 75% background transparency for a futuristic see-through visual effect.
  - **`HIDE`**: Completely occludes the hand behind the canvas background layer.
  - **`NORMAL`**: Standard webcam hand overlay.

---

### 🖐️ Gesture & Keyboard Control Reference

#### Hand Gestures
| Gesture | Action in Mode A (Setup) | Action in Mode B (Air Drawing) |
| :--- | :--- | :--- |
| ☝️ **Index Extended** | HUD Touch Interaction | Air Drawing / Air Eraser |
| ✋ **Open Palm** | Paint Canvas Mask Area | HUD Touch Interaction |
| ✊ **Fist** | Erase Canvas Mask Area | Erase Drawn Ink Strokes |
| ✌️ **Two-Finger Swipe** *(Left Hand)* | Toggle Mode A ↔ Mode B | Toggle Mode A ↔ Mode B |

#### Keyboard Shortcuts
| Key | Action |
| :--- | :--- |
| `b` | Recapture static background frame |
| `m` / `t` / `Tab` | Toggle between Mode A and Mode B |
| `h` | Cycle hand occlusion modes (`GHOST` → `HIDE` → `NORMAL`) |
| `q` / `ESC` | Exit application |

---

## 🏗️ Architecture & Project Structure

```
Magic-Air-Canvas/
├── main.py           # Core application loop, frame pipeline, rendering & event handling
├── gestures.py       # MediaPipe Hand Landmarker setup & 3D vector gesture recognition
├── hud.py            # Cyberpunk HUD overlay, reticle graphics, touch buttons & toast system
├── filters.py        # 1-Euro Filter coordinate smoothing & multi-frame GestureDebouncer
├── utils.py          # Spatial helper functions, coordinate mappers & UI drawing primitives
└── requirements.txt  # Dependencies (OpenCV, MediaPipe, NumPy)
```

---

## 🚀 Getting Started

### 📋 Prerequisites
- Python 3.8+
- Webcam / Camera input device

### 📥 Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/your-username/Magic-Air-Canvas.git
   cd Magic-Air-Canvas
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   python main.py
   ```

> **Note**: On the first run, the app automatically downloads the MediaPipe `hand_landmarker.task` model file if it is not present in the root directory.

---

## 💡 Tech Stack
- **Python 3**: Core language
- **OpenCV (`opencv-python`)**: Computer vision, frame manipulation, drawing engine, and rendering
- **MediaPipe (`mediapipe`)**: 21 3D hand landmark extraction and tracking tasks
- **NumPy**: Matrix operations, mask blending, and vector spatial geometry

---

- **Owner**: Vikash
One commit at a time 😊

