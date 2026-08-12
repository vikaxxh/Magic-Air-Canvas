import cv2
import numpy as np
from utils import draw_rounded_rect, put_text_centered

def draw_cyberpunk_reticle(img, x, y, curr_time, active_tool='DRAW', draw_color=(255, 255, 0), brush_size=6):
    r_outer = 18
    r_inner = 7
    reticle_color = (0, 255, 255) if active_tool == 'ERASER' else draw_color
    b_len = 6
    cv2.line(img, (x - r_outer, y - r_outer), (x - r_outer + b_len, y - r_outer), reticle_color, 2, cv2.LINE_AA)
    cv2.line(img, (x - r_outer, y - r_outer), (x - r_outer, y - r_outer + b_len), reticle_color, 2, cv2.LINE_AA)
    cv2.line(img, (x + r_outer, y - r_outer), (x + r_outer - b_len, y - r_outer), reticle_color, 2, cv2.LINE_AA)
    cv2.line(img, (x + r_outer, y - r_outer), (x + r_outer, y - r_outer + b_len), reticle_color, 2, cv2.LINE_AA)
    cv2.line(img, (x - r_outer, y + r_outer), (x - r_outer + b_len, y + r_outer), reticle_color, 2, cv2.LINE_AA)
    cv2.line(img, (x - r_outer, y + r_outer), (x - r_outer, y - r_outer + b_len), reticle_color, 2, cv2.LINE_AA)
    cv2.line(img, (x + r_outer, y + r_outer), (x + r_outer - b_len, y + r_outer), reticle_color, 2, cv2.LINE_AA)
    cv2.line(img, (x + r_outer, y + r_outer), (x + r_outer, y + r_outer - b_len), reticle_color, 2, cv2.LINE_AA)
    angle_offset = curr_time * 120.0 % 360.0
    for base_deg in [0, 90, 180, 270]:
        rad = np.radians(base_deg + angle_offset)
        x_start = int(x + (r_inner + 2) * np.cos(rad))
        y_start = int(y + (r_inner + 2) * np.sin(rad))
        x_end = int(x + (r_outer - 2) * np.cos(rad))
        y_end = int(y + (r_outer - 2) * np.sin(rad))
        cv2.line(img, (x_start, y_start), (x_end, y_end), (255, 255, 255), 1, cv2.LINE_AA)
    cv2.circle(img, (x, y), r_inner, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.circle(img, (x, y), 3, reticle_color, -1)
    tag_x, tag_y = (x + r_outer + 8, y + 4)
    if tag_x < img.shape[1] - 80:
        cv2.rectangle(img, (tag_x - 2, tag_y - 12), (tag_x + 75, tag_y + 4), (15, 18, 24), -1)
        cv2.rectangle(img, (tag_x - 2, tag_y - 12), (tag_x + 75, tag_y + 4), reticle_color, 1)
        tool_lbl = 'ERASE' if active_tool == 'ERASER' else f'{brush_size}PX'
        cv2.putText(img, f'X:{x} {tool_lbl}', (tag_x + 2, tag_y - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.32, (255, 255, 255), 1, cv2.LINE_AA)

def render_hud_toast(img, message, curr_time, end_time):
    if curr_time < end_time and message:
        h, w, _ = img.shape
        banner_w, banner_h = (440, 42)
        bx1, by1 = ((w - banner_w) // 2, 95)
        bx2, by2 = (bx1 + banner_w, by1 + banner_h)
        rem_time = end_time - curr_time
        alpha = min(1.0, rem_time / 0.3)
        overlay = img.copy()
        draw_rounded_rect(overlay, (bx1, by1), (bx2, by2), (18, 24, 36), -1, radius=8)
        draw_rounded_rect(overlay, (bx1, by1), (bx2, by2), (0, 255, 255), 2, radius=8)
        put_text_centered(overlay, message, ((bx1 + bx2) // 2, (by1 + by2) // 2), 0.42, (255, 255, 255), 1)
        cv2.addWeighted(overlay, alpha, img, 1.0 - alpha, 0, img)

def render_hud(frame, active_mode, canvas_style, show_outline, draw_color, brush_size, active_tool, hand_mode='GHOST'):
    h, w, c = frame.shape
    header_h = 85
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, header_h), (20, 22, 28), -1)
    cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)
    badge_accent = (255, 255, 0) if active_mode == 'MODE_A' else (255, 0, 255)
    cv2.line(frame, (0, header_h - 1), (w, header_h - 1), badge_accent, 2)
    buttons = []
    draw_rounded_rect(frame, (15, 15), (230, 70), (35, 40, 52), -1, radius=6)
    draw_rounded_rect(frame, (15, 15), (230, 70), badge_accent, 2, radius=6)
    mode_title = 'MODE A: CANVAS SETUP' if active_mode == 'MODE_A' else 'MODE B: AIR DRAWING'
    put_text_centered(frame, mode_title, (122, 32), 0.45, badge_accent, 2)
    mode_sub = '[2-FINGER SWIPE TO TOGGLE]'
    put_text_centered(frame, mode_sub, (122, 53), 0.35, (180, 190, 200), 1)
    buttons.append({'rect': (15, 15, 230, 70), 'action': 'toggle_mode'})
    start_x = 250
    button_h = 45
    y1, y2 = (20, 20 + button_h)
    gap = 12
    if active_mode == 'MODE_A':
        w_btn = 95
        x1, x2 = (start_x, start_x + w_btn)
        is_active = canvas_style == 'CLEAR_BG'
        bg_col = (50, 70, 90) if is_active else (35, 40, 50)
        draw_rounded_rect(frame, (x1, y1), (x2, y2), bg_col, -1)
        draw_rounded_rect(frame, (x1, y1), (x2, y2), (255, 255, 0) if is_active else (80, 90, 100), 2 if is_active else 1)
        put_text_centered(frame, 'CLEAR BG', ((x1 + x2) // 2, (y1 + y2) // 2), 0.38, (255, 255, 255), 1)
        buttons.append({'rect': (x1, y1, x2, y2), 'action': 'set_clear_bg'})
        start_x = x2 + gap
        w_btn = 95
        x1, x2 = (start_x, start_x + w_btn)
        is_active = canvas_style == 'COLOR_BG'
        bg_col = (50, 70, 90) if is_active else (35, 40, 50)
        draw_rounded_rect(frame, (x1, y1), (x2, y2), bg_col, -1)
        draw_rounded_rect(frame, (x1, y1), (x2, y2), (255, 255, 0) if is_active else (80, 90, 100), 2 if is_active else 1)
        put_text_centered(frame, 'COLOR BG', ((x1 + x2) // 2, (y1 + y2) // 2), 0.38, (255, 255, 255), 1)
        buttons.append({'rect': (x1, y1, x2, y2), 'action': 'set_color_bg'})
        start_x = x2 + gap
        w_btn = 120
        x1, x2 = (start_x, start_x + w_btn)
        bg_col = (40, 80, 50) if show_outline else (35, 40, 50)
        draw_rounded_rect(frame, (x1, y1), (x2, y2), bg_col, -1)
        draw_rounded_rect(frame, (x1, y1), (x2, y2), (0, 255, 0) if show_outline else (80, 90, 100), 2 if show_outline else 1)
        txt = 'OUTLINE: ON' if show_outline else 'OUTLINE: OFF'
        put_text_centered(frame, txt, ((x1 + x2) // 2, (y1 + y2) // 2), 0.38, (255, 255, 255), 1)
        buttons.append({'rect': (x1, y1, x2, y2), 'action': 'toggle_outline'})
        start_x = x2 + gap
        w_btn = 100
        x1, x2 = (start_x, start_x + w_btn)
        draw_rounded_rect(frame, (x1, y1), (x2, y2), (35, 35, 60), -1)
        draw_rounded_rect(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
        put_text_centered(frame, 'RESET MASK', ((x1 + x2) // 2, (y1 + y2) // 2), 0.35, (100, 100, 255), 1)
        buttons.append({'rect': (x1, y1, x2, y2), 'action': 'reset_mask'})
        start_x = x2 + gap
        w_btn = 110
        x1, x2 = (start_x, start_x + w_btn)
        h_color = (0, 255, 255) if hand_mode == 'HIDE' else (255, 150, 0) if hand_mode == 'GHOST' else (150, 150, 150)
        draw_rounded_rect(frame, (x1, y1), (x2, y2), (40, 45, 55), -1)
        draw_rounded_rect(frame, (x1, y1), (x2, y2), h_color, 2)
        put_text_centered(frame, f'HAND: {hand_mode}', ((x1 + x2) // 2, (y1 + y2) // 2), 0.35, (255, 255, 255), 1)
        buttons.append({'rect': (x1, y1, x2, y2), 'action': 'toggle_hand_mode'})
    else:
        colors = [('CYAN', (255, 255, 0)), ('MAGENTA', (255, 0, 255)), ('YELLOW', (0, 255, 255)), ('GREEN', (0, 255, 0))]
        for name, bgr in colors:
            w_btn = 75
            x1, x2 = (start_x, start_x + w_btn)
            is_active = active_tool == 'DRAW' and draw_color == bgr
            draw_rounded_rect(frame, (x1, y1), (x2, y2), (35, 40, 50), -1)
            cv2.circle(frame, (x1 + 18, (y1 + y2) // 2), 7, bgr, -1)
            if is_active:
                draw_rounded_rect(frame, (x1, y1), (x2, y2), (255, 255, 255), 2)
            put_text_centered(frame, name, (x1 + 48, (y1 + y2) // 2), 0.32, (230, 230, 230), 1)
            buttons.append({'rect': (x1, y1, x2, y2), 'action': 'set_color', 'val': bgr})
            start_x = x2 + gap
        brush_sizes = [('S', 4), ('M', 8), ('L', 14)]
        for lbl, sz in brush_sizes:
            w_btn = 40
            x1, x2 = (start_x, start_x + w_btn)
            is_active = brush_size == sz
            draw_rounded_rect(frame, (x1, y1), (x2, y2), (50, 55, 70) if is_active else (35, 40, 50), -1)
            if is_active:
                draw_rounded_rect(frame, (x1, y1), (x2, y2), (255, 0, 255), 2)
            put_text_centered(frame, lbl, ((x1 + x2) // 2, (y1 + y2) // 2), 0.38, (255, 255, 255), 1)
            buttons.append({'rect': (x1, y1, x2, y2), 'action': 'set_brush_size', 'val': sz})
            start_x = x2 + gap
        w_btn = 75
        x1, x2 = (start_x, start_x + w_btn)
        is_active = active_tool == 'ERASER'
        draw_rounded_rect(frame, (x1, y1), (x2, y2), (60, 60, 80) if is_active else (35, 40, 50), -1)
        draw_rounded_rect(frame, (x1, y1), (x2, y2), (0, 255, 255) if is_active else (80, 90, 100), 2 if is_active else 1)
        put_text_centered(frame, 'ERASER', ((x1 + x2) // 2, (y1 + y2) // 2), 0.35, (255, 255, 255), 1)
        buttons.append({'rect': (x1, y1, x2, y2), 'action': 'set_eraser'})
        start_x = x2 + gap
        w_btn = 80
        x1, x2 = (start_x, start_x + w_btn)
        draw_rounded_rect(frame, (x1, y1), (x2, y2), (35, 35, 60), -1)
        draw_rounded_rect(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
        put_text_centered(frame, 'CLEAR INK', ((x1 + x2) // 2, (y1 + y2) // 2), 0.32, (100, 100, 255), 1)
        buttons.append({'rect': (x1, y1, x2, y2), 'action': 'clear_ink'})
        start_x = x2 + gap
        w_btn = 100
        x1, x2 = (start_x, start_x + w_btn)
        h_color = (0, 255, 255) if hand_mode == 'HIDE' else (255, 150, 0) if hand_mode == 'GHOST' else (150, 150, 150)
        draw_rounded_rect(frame, (x1, y1), (x2, y2), (40, 45, 55), -1)
        draw_rounded_rect(frame, (x1, y1), (x2, y2), h_color, 2)
        put_text_centered(frame, f'HAND: {hand_mode}', ((x1 + x2) // 2, (y1 + y2) // 2), 0.32, (255, 255, 255), 1)
        buttons.append({'rect': (x1, y1, x2, y2), 'action': 'toggle_hand_mode'})
    return (frame, buttons)

def check_button_click(x, y, buttons):
    for btn in buttons:
        x1, y1, x2, y2 = btn['rect']
        if x1 <= x <= x2 and y1 <= y <= y2:
            return btn
    return None
