import win32gui
import win32process
import psutil
from mss import mss
import numpy as np
import cv2
import time
from paddleocr import PaddleOCR
import tempfile
import os
import hud
import threading

PROBES = [
    (0.50, 0.50), (0.55, 0.50), (0.45, 0.50), (0.50, 0.45), (0.50, 0.50), (0.50, 0.55)
]
MODAL_BOX = {
    "x": 0.328,   # left
    "y": 0.22,    # top
    "w": 0.35,
    "h": 0.15
}
ocr = PaddleOCR(use_angle_cls=False, lang='en')

def getWindow():
    def enum_handler(hwnd, results):        
        title = win32gui.GetWindowText(hwnd)
        
        if "NL Hold'em" in title:
            rect = win32gui.GetWindowRect(hwnd)
            results.append((hwnd, rect))

    windows = []
    win32gui.EnumWindows(enum_handler, windows)

    return windows

def capture_window(rect):
    left, top, right, bottom = rect
    width = right - left
    height = bottom - top

    with mss() as sct:
        monitor = {
            "left": left,
            "top": top,
            "width": width,
            "height": height
        }
        img = sct.grab(monitor)
        frame = np.array(img)
    
    return frame

def looks_like_modal(pixel):
    b, g, r, _ = pixel
    return r == 48 and g == 49 and b == 54

def detect_player_note_modal(frame):
    h, w, _ = frame.shape
    hits = 0

    for px, py in PROBES:
        x = int(w * px)
        y = int(h * py)
        if looks_like_modal(frame[y, x]):
            hits += 1

    return hits >= int(len(PROBES) * 0.6)

def crop_modal(frame):
    h, w, _ = frame.shape

    x = int(w * MODAL_BOX["x"])
    y = int(h * MODAL_BOX["y"])
    mw = int(w * MODAL_BOX["w"])
    mh = int(h * MODAL_BOX["h"])

    return frame[y:y+mh, x:x+mw]

def ocr_player_name(name_img):
    result = ocr.predict(name_img)

    if not result or len(result) == 0:
        return None

    # Access the recognized text
    rec_texts = result[0].get("rec_texts", [])
    rec_scores = result[0].get("rec_scores", [])

    if rec_texts and rec_scores:
        return rec_texts[0]  # first detected text
    return None

def ocr_loop():
    while True:
        windows = getWindow()
        if not windows:
            time.sleep(1)
            continue
        
        players = []

        for i in range(len(windows)):
            hwnd, rect = windows[i]
            frame = capture_window(rect)

            if detect_player_note_modal(frame):
                modal = crop_modal(frame)
                modal_bgr = cv2.cvtColor(modal, cv2.COLOR_BGRA2BGR)
                player_name = ocr_player_name(modal_bgr)
                if player_name:
                    players.append(player_name)
        
        hud.mainWindow.update_text_signal.emit(players)

        time.sleep(0.5)

if __name__ == "__main__":
    threading.Thread(target=ocr_loop, daemon=True).start()
    hud.run()