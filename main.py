import os
import sys
import time
import cv2
import numpy as np
import mediapipe as mp
from collections import deque

from utils import get_landmark_coords
from filters import OneEuroFilter, GestureDebouncer
from gestures import detector, classify_gesture
from hud import render_hud, render_hud_toast, draw_cyberpunk_reticle, check_button_click

def main():
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    if not cap.isOpened():
        print('[ERROR] Could not open webcam feed.')
        sys.exit(1)
    print('[INFO] Virtual Canvas Studio Started.')
    print("[INFO] Press 'b' to capture background. Press 'q' or ESC to exit.")
    background_frame = None
    for _ in range(5):
        ret, frame = cap.read()
    if ret:
        background_frame = cv2.flip(frame, 1)
        print('[INFO] Initial background frame auto-captured.')
    h, w, c = frame.shape
    active_mode = 'MODE_A'
    canvas_mask = np.zeros((h, w), dtype=np.uint8)
    ink_canvas = np.zeros((h, w, 3), dtype=np.uint8)
    canvas_style = 'CLEAR_BG'
    bg_color = (40, 40, 40)
    show_outline = False
    draw_color = (255, 255, 0)
    brush_size = 6
    active_tool = 'DRAW'
    hand_mode = 'GHOST'
    last_swipe_time = 0.0
    swipe_start_x = None
    swipe_start_y = None
    toast_msg = ''
    toast_end_time = 0.0
    filter_x = OneEuroFilter(min_cutoff=0.5, beta=0.03, d_cutoff=1.0)
    filter_y = OneEuroFilter(min_cutoff=0.5, beta=0.03, d_cutoff=1.0)
    left_debouncer = GestureDebouncer(history_size=4)
    right_debouncer = GestureDebouncer(history_size=4)
    smooth_x, smooth_y = (0, 0)
    prev_draw_point = None
    last_button_click_time = 0.0
    fps_start_time = time.time()
    fps_frame_count = 0
    fps = 30.0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        frame = cv2.flip(frame, 1)
        curr_time = time.time()
        fps_frame_count += 1
        if curr_time - fps_start_time >= 1.0:
            fps = fps_frame_count / (curr_time - fps_start_time)
            fps_frame_count = 0
            fps_start_time = curr_time
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        detection_result = detector.detect(mp_image)
        left_hand_landmarks = None
        right_hand_landmarks = None
        hand_mask = np.zeros((h, w), dtype=np.uint8)
        if detection_result.hand_landmarks and detection_result.handedness:
            for i, hand_lms in enumerate(detection_result.hand_landmarks):
                raw_label = detection_result.handedness[i][0].category_name
                corrected_label = 'Left' if raw_label == 'Right' else 'Right'
                if corrected_label == 'Left':
                    left_hand_landmarks = hand_lms
                else:
                    right_hand_landmarks = hand_lms
                if hand_mode in ['HIDE', 'GHOST']:
                    pts = np.array([get_landmark_coords(lm, h, w) for lm in hand_lms], dtype=np.int32)
                    hull = cv2.convexHull(pts)
                    cv2.fillConvexPoly(hand_mask, hull, 255)
            if hand_mode in ['HIDE', 'GHOST']:
                small_mask = cv2.resize(hand_mask, (w // 4, h // 4), interpolation=cv2.INTER_NEAREST)
                kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
                small_mask = cv2.dilate(small_mask, kernel)
                hand_mask = cv2.resize(small_mask, (w, h), interpolation=cv2.INTER_NEAREST)
        if left_hand_landmarks:
            raw_left_gesture = classify_gesture(left_hand_landmarks)
            gesture = left_debouncer.update(raw_left_gesture)
            wrist_x, wrist_y = get_landmark_coords(left_hand_landmarks[0], h, w)
            cv2.circle(frame, (wrist_x, wrist_y), 10, (255, 0, 255), 2)
            cv2.putText(frame, 'L-CTRL', (wrist_x - 20, wrist_y + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 0, 255), 1)
            if gesture == 'TWO_FINGERS_EXTENDED':
                if swipe_start_x is None:
                    swipe_start_x = wrist_x
                    swipe_start_y = wrist_y
                else:
                    dx = wrist_x - swipe_start_x
                    dy = wrist_y - swipe_start_y
                    if abs(dx) > 65 and abs(dy) < 45 and (curr_time - last_swipe_time > 0.6):
                        active_mode = 'MODE_B' if active_mode == 'MODE_A' else 'MODE_A'
                        last_swipe_time = curr_time
                        swipe_start_x = None
                        swipe_start_y = None
                        prev_draw_point = None
                        toast_msg = f"SWIPED TO: {'MODE B (AIR DRAWING)' if active_mode == 'MODE_B' else 'MODE A (CANVAS SETUP)'}"
                        toast_end_time = curr_time + 1.8
                        print(f'[MODE TOGGLE] Switched to {active_mode}')
            else:
                swipe_start_x = None
                swipe_start_y = None
        else:
            swipe_start_x = None
            swipe_start_y = None
        if right_hand_landmarks:
            raw_right_gesture = classify_gesture(right_hand_landmarks)
            gesture = right_debouncer.update(raw_right_gesture)
            raw_idx_x = right_hand_landmarks[8].x * w
            raw_idx_y = right_hand_landmarks[8].y * h
            index_x, index_y = (int(raw_idx_x), int(raw_idx_y))
            palm_x, palm_y = get_landmark_coords(right_hand_landmarks[9], h, w)
            wrist_x, wrist_y = get_landmark_coords(right_hand_landmarks[0], h, w)
            smooth_fx = filter_x.filter(raw_idx_x, curr_time)
            smooth_fy = filter_y.filter(raw_idx_y, curr_time)
            smooth_x = min(max(int(smooth_fx), 0), w - 1)
            smooth_y = min(max(int(smooth_fy), 0), h - 1)
            header_h = 85
            if index_y <= header_h and gesture in ['INDEX_EXTENDED', 'OPEN_PALM']:
                if curr_time - last_button_click_time > 0.4:
                    _, buttons = render_hud(frame, active_mode, canvas_style, show_outline, draw_color, brush_size, active_tool, hand_mode)
                    clicked_btn = check_button_click(index_x, index_y, buttons)
                    if clicked_btn:
                        act = clicked_btn['action']
                        if act == 'toggle_mode':
                            active_mode = 'MODE_B' if active_mode == 'MODE_A' else 'MODE_A'
                            prev_draw_point = None
                            toast_msg = f'HUD TOGGLE: {active_mode}'
                            toast_end_time = curr_time + 1.5
                        elif act == 'toggle_hand_mode':
                            hand_modes = ['HIDE', 'GHOST', 'NORMAL']
                            hand_mode = hand_modes[(hand_modes.index(hand_mode) + 1) % len(hand_modes)]
                            toast_msg = f'HAND OCCLUSION: {hand_mode}'
                            toast_end_time = curr_time + 1.5
                        elif act == 'set_clear_bg':
                            canvas_style = 'CLEAR_BG'
                        elif act == 'set_color_bg':
                            canvas_style = 'COLOR_BG'
                        elif act == 'toggle_outline':
                            show_outline = not show_outline
                        elif act == 'reset_mask':
                            canvas_mask.fill(0)
                            toast_msg = 'CANVAS MASK RESET'
                            toast_end_time = curr_time + 1.5
                        elif act == 'set_color':
                            active_tool = 'DRAW'
                            draw_color = clicked_btn['val']
                        elif act == 'set_brush_size':
                            brush_size = clicked_btn['val']
                        elif act == 'set_eraser':
                            active_tool = 'ERASER'
                        elif act == 'clear_ink':
                            ink_canvas.fill(0)
                            toast_msg = 'INK CANVAS CLEARED'
                            toast_end_time = curr_time + 1.5
                        last_button_click_time = curr_time
                prev_draw_point = None
            elif active_mode == 'MODE_A':
                prev_draw_point = None
                if gesture == 'OPEN_PALM':
                    cv2.circle(canvas_mask, (palm_x, palm_y), 75, 255, -1)
                    cv2.circle(canvas_mask, (wrist_x, wrist_y), 75, 255, -1)
                elif gesture == 'FIST':
                    cv2.circle(canvas_mask, (palm_x, palm_y), 75, 0, -1)
                    cv2.circle(canvas_mask, (wrist_x, wrist_y), 75, 0, -1)
            elif active_mode == 'MODE_B':
                if gesture == 'INDEX_EXTENDED':
                    if canvas_mask[smooth_y, smooth_x] == 255:
                        current_color = (0, 0, 0) if active_tool == 'ERASER' else draw_color
                        current_thickness = brush_size * 2 if active_tool == 'ERASER' else brush_size
                        if prev_draw_point is not None:
                            p1 = prev_draw_point
                            p2 = (smooth_x, smooth_y)
                            stroke_dist = np.hypot(p2[0] - p1[0], p2[1] - p1[1])
                            if stroke_dist > 12:
                                mid_pt = ((p1[0] + p2[0]) // 2, (p1[1] + p2[1]) // 2)
                                cv2.line(ink_canvas, p1, mid_pt, current_color, current_thickness, cv2.LINE_AA)
                                cv2.line(ink_canvas, mid_pt, p2, current_color, current_thickness, cv2.LINE_AA)
                            else:
                                cv2.line(ink_canvas, p1, p2, current_color, current_thickness, cv2.LINE_AA)
                        prev_draw_point = (smooth_x, smooth_y)
                    else:
                        prev_draw_point = None
                elif gesture == 'FIST':
                    cv2.circle(ink_canvas, (palm_x, palm_y), 65, (0, 0, 0), -1)
                    prev_draw_point = None
                else:
                    prev_draw_point = None
        else:
            prev_draw_point = None
        output = frame.copy()
        mask_bool = canvas_mask == 255
        if canvas_style == 'CLEAR_BG' and background_frame is not None:
            output[mask_bool] = background_frame[mask_bool]
        elif canvas_style == 'COLOR_BG':
            output[mask_bool] = bg_color
        if hand_mode in ['HIDE', 'GHOST']:
            hand_in_canvas = (hand_mask == 255) & mask_bool
            bg_layer = background_frame if canvas_style == 'CLEAR_BG' and background_frame is not None else bg_color
            if hand_mode == 'HIDE':
                if isinstance(bg_layer, np.ndarray):
                    output[hand_in_canvas] = bg_layer[hand_in_canvas]
                else:
                    output[hand_in_canvas] = bg_layer
            elif hand_mode == 'GHOST':
                if isinstance(bg_layer, np.ndarray):
                    blended = cv2.addWeighted(bg_layer, 0.75, frame, 0.25, 0)
                    output[hand_in_canvas] = blended[hand_in_canvas]
        if show_outline:
            contours, _ = cv2.findContours(canvas_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if contours:
                cv2.drawContours(output, contours, -1, (255, 255, 255), 4, cv2.LINE_AA)
                cv2.drawContours(output, contours, -1, (0, 255, 255), 2, cv2.LINE_AA)
        ink_gray = cv2.cvtColor(ink_canvas, cv2.COLOR_BGR2GRAY)
        ink_bool = ink_gray > 0
        valid_ink = ink_bool & mask_bool
        output[valid_ink] = ink_canvas[valid_ink]
        if active_mode == 'MODE_B' and right_hand_landmarks:
            g = classify_gesture(right_hand_landmarks)
            if g == 'INDEX_EXTENDED' and smooth_x > 0 and (smooth_y > 0):
                draw_cyberpunk_reticle(output, smooth_x, smooth_y, curr_time, active_tool, draw_color, brush_size)
        output, _ = render_hud(output, active_mode, canvas_style, show_outline, draw_color, brush_size, active_tool, hand_mode)
        render_hud_toast(output, toast_msg, curr_time, toast_end_time)
        cv2.putText(output, f'FPS: {fps:.1f}', (15, h - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1, cv2.LINE_AA)
        cv2.imshow('Virtual Canvas Studio', output)
        key = cv2.waitKey(1) & 255
        if key in [27, ord('q')]:
            print('[INFO] Exiting Virtual Canvas Studio...')
            break
        elif key in [ord('m'), ord('t'), 9]:
            active_mode = 'MODE_B' if active_mode == 'MODE_A' else 'MODE_A'
            prev_draw_point = None
            print(f'[KEYBOARD TOGGLE] Switched to {active_mode}')
        elif key == ord('h'):
            hand_modes = ['HIDE', 'GHOST', 'NORMAL']
            hand_mode = hand_modes[(hand_modes.index(hand_mode) + 1) % len(hand_modes)]
            print(f'[HAND MODE] Changed to {hand_mode}')
        elif key == ord('b'):
            background_frame = frame.copy()
            print('[INFO] Static background frame re-captured.')
    cap.release()
    cv2.destroyAllWindows()

if __name__ == '__main__':
    main()
