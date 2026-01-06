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
    "x": 0.328, "y": 0.22, "w": 0.35,"h": 0.15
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

def captureWindow(rect):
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

def checkPixelColor(pixel):
    b, g, r, _ = pixel
    return r == 48 and g == 49 and b == 54

def checkForPlayerNote(frame):
    h, w, _ = frame.shape
    hits = 0

    for px, py in PROBES:
        x = int(w * px)
        y = int(h * py)
        if checkPixelColor(frame[y, x]):
            hits += 1

    return hits >= int(len(PROBES) * 0.6)

def cropFrame(frame):
    h, w, _ = frame.shape

    x = int(w * MODAL_BOX["x"])
    y = int(h * MODAL_BOX["y"])
    mw = int(w * MODAL_BOX["w"])
    mh = int(h * MODAL_BOX["h"])

    return frame[y:y+mh, x:x+mw]

def OCRPlayerName(name_img):
    result = ocr.predict(name_img)

    if not result or len(result) == 0:
        return None

    rec_texts = result[0].get("rec_texts", [])
    rec_scores = result[0].get("rec_scores", [])

    if rec_texts and rec_scores:
        return rec_texts[0]
    return None

def OCRLoop():
    while True:
        windows = getWindow()
        if not windows:
            time.sleep(1)
            continue
        
        players = []

        for i in range(len(windows)):
            hwnd, rect = windows[i]
            frame = captureWindow(rect)

            if checkForPlayerNote(frame):
                modal = cropFrame(frame)
                modal_bgr = cv2.cvtColor(modal, cv2.COLOR_BGRA2BGR)
                player_name = OCRPlayerName(modal_bgr)
                if player_name:
                    players.append(player_name)
        
        hud.mainWindow.update_text_signal.emit(players)

        time.sleep(0.5)

if __name__ == "__main__":
    threading.Thread(target=OCRLoop, daemon=True).start()
    hud.run()