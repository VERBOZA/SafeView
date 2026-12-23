"""SafeView: blurs the main screen when nudity is detected. Quit: Ctrl+Shift+Q."""
import ctypes
import signal
import os
import sys
import time

import cv2
import mss
import nudenet
import onnxruntime
import numpy as np
from nudenet import NudeDetector
from pycaw.pycaw import AudioUtilities
from PyQt6.QtCore import QSettings, Qt, QThread, pyqtSignal
from PyQt6.QtGui import QActionGroup, QColor, QIcon, QImage, QPixmap
from PyQt6.QtWidgets import QApplication, QLabel, QMenu, QSystemTrayIcon
from scene_check import SceneChecker

# Body parts that trigger the blur. Other settings are in the tray menu.
BLOCKED = {
    "FEMALE_BREAST_EXPOSED",
    "FEMALE_GENITALIA_EXPOSED",
    "MALE_GENITALIA_EXPOSED",
    "BUTTOCKS_EXPOSED",
    "ANUS_EXPOSED",
}
STRICT = {                               # partly covered bodies
    "BUTTOCKS_COVERED",
    "FEMALE_BREAST_COVERED",
    "FEMALE_GENITALIA_COVERED",
}
FACES = {"FACE_FEMALE", "FACE_MALE"}     # used by test mode only


def make_detector():
    """A detector that uses only 2 CPU threads, so the video stays smooth."""
    detector = NudeDetector()
    options = onnxruntime.SessionOptions()
    options.intra_op_num_threads = 2
    options.inter_op_num_threads = 1
    options.add_session_config_entry("session.intra_op.allow_spinning", "0")
    model = os.path.join(os.path.dirname(nudenet.__file__), "320n.onnx")
    detector.onnx_session = onnxruntime.InferenceSession(
        model, options, providers=["CPUExecutionProvider"])
    return detector


def get_volume():
    """Returns the Windows volume control of the current speakers."""
    speakers = AudioUtilities.GetSpeakers()
    if hasattr(speakers, "EndpointVolume"):     # newer pycaw
        return speakers.EndpointVolume
    from comtypes import CLSCTX_ALL             # older pycaw
    from pycaw.pycaw import IAudioEndpointVolume
    interface = speakers.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    return interface.QueryInterface(IAudioEndpointVolume)


def key_down(code):
    return ctypes.windll.user32.GetAsyncKeyState(code) & 0x8000


class Watcher(QThread):
    """Looks at the screen in the background."""
    show_blur = pyqtSignal(QImage)
    hide_blur = pyqtSignal()
    quit_app = pyqtSignal()

    enabled = True
    test_mode = False
    strict = True
    threshold = 0.35
    hold = 3

    def run(self):
        detector = make_detector()
        scenes = SceneChecker()
        last_seen = 0
        old_small = None       # tiny copy of the last checked screen
        old_settings = None
        hit = False
        zoom = False
        scene_hit = False    # last answer of the second AI
        scene_time = 0
        with mss.mss() as screen:
            monitor = screen.monitors[1]
            while True:
                if key_down(0x11) and key_down(0x10) and key_down(ord("Q")):
                    self.quit_app.emit()
                    return

                if not self.enabled:
                    last_seen = 0
                    old_small, hit = None, False
                    self.hide_blur.emit()
                    time.sleep(0.2)
                    continue

                started = time.time()
                frame = np.array(screen.grab(monitor))[:, :, :3].copy()

                # Only run the AI when the picture or the settings changed
                small = cv2.resize(frame, (160, 90), interpolation=cv2.INTER_AREA)
                settings = (self.threshold, self.test_mode, self.strict)
                changed = (old_small is None or settings != old_settings
                           or np.count_nonzero(cv2.absdiff(small, old_small) > 12) > 100)
                if changed:
                    old_small, old_settings = small, settings
                    blocked = BLOCKED | FACES if self.test_mode else BLOCKED
                    if self.strict:
                        blocked = blocked | STRICT

                    def check(picture):
                        return any(d["class"] in blocked and d["score"] >= self.threshold
                                   for d in detector.detect(picture))

                    # Check the whole screen, then a zoomed middle part,
                    # which helps with small or distant people
                    h, w = frame.shape[:2]
                    middle = frame[h // 6: h * 5 // 6, w // 6: w * 5 // 6]
                    first, second = (middle, frame) if zoom else (frame, middle)
                    hit = check(first)
                    if not hit:
                        hit = check(second)
                        if hit:
                            zoom = not zoom    # try the successful view first
                    # Nothing found: ask the second AI about the whole scene
                    if not hit and self.strict:
                        if time.time() - scene_time >= 0.7:    # heavy, so not every time
                            scene_hit = scenes.score(frame) >= self.threshold + 0.2
                            scene_time = time.time()
                        else:
                            old_small = None    # look again on the next round
                        hit = scene_hit
                if hit:
                    last_seen = time.time()

                if time.time() - last_seen < self.hold:
                    # shrinking to a tiny image makes a very strong blur
                    tiny = cv2.resize(frame, (32, 18), interpolation=cv2.INTER_AREA)
                    image = QImage(tiny.data, 32, 18, 32 * 3, QImage.Format.Format_BGR888)
                    self.show_blur.emit(image.copy())
                else:
                    self.hide_blur.emit()
                time.sleep(max(0.1, 0.3 - (time.time() - started)))


def main():
    if sys.stderr is None:      # started without a black window: log errors to a file
        folder = os.path.dirname(os.path.abspath(__file__))
        sys.stderr = sys.stdout = open(os.path.join(folder, "safeview_log.txt"), "w")
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    # "Below normal" priority: the video player goes first
    kernel = ctypes.windll.kernel32
    kernel.GetCurrentProcess.restype = ctypes.c_void_p
    kernel.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint]
    kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000)

    app = QApplication(sys.argv)

    overlay = QLabel()
    overlay.setWindowFlags(
        Qt.WindowType.FramelessWindowHint
        | Qt.WindowType.WindowStaysOnTopHint
        | Qt.WindowType.WindowTransparentForInput   # clicks pass through
        | Qt.WindowType.Tool
    )
    overlay.setScaledContents(True)
    overlay.setGeometry(app.primaryScreen().geometry())

    # Hide the overlay from screen capture, so the app can see "under" it
    overlay.show()
    ok = ctypes.windll.user32.SetWindowDisplayAffinity(int(overlay.winId()), 0x11)
    overlay.hide()
    if not ok:
        ctypes.windll.user32.MessageBoxW(
            None, "SafeView needs Windows 10 (2004) or newer.", "SafeView", 0x10)
        return

    muted_before = None   # None = SafeView has not muted anything
    volume = None

    def mute():
        nonlocal muted_before, volume
        if muted_before is None:
            volume = get_volume()
            muted_before = volume.GetMute()
            volume.SetMute(1, None)

    def unmute():
        nonlocal muted_before
        if muted_before is not None:
            volume.SetMute(muted_before, None)   # put it back as it was
            muted_before = None

    def hide():
        overlay.hide()
        unmute()

    def show(image):
        if not watcher.enabled:
            return
        overlay.setPixmap(QPixmap.fromImage(image.scaled(
            overlay.size(),
            Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )))
        overlay.show()
        mute()

    saved = QSettings("SafeView", "SafeView")   # remembers your choices
    watcher = Watcher()
    watcher.strict = saved.value("strict", True, type=bool)
    watcher.test_mode = saved.value("test_mode", False, type=bool)
    watcher.threshold = saved.value("threshold", 0.35, type=float)
    watcher.hold = saved.value("hold", 2, type=int)

    def icon(color):
        square = QPixmap(64, 64)
        square.fill(QColor(color))
        return QIcon(square)

    app.setQuitOnLastWindowClosed(False)
    tray = QSystemTrayIcon(icon("green"))
    tray.setToolTip("SafeView: on")
    menu = QMenu()

    def set_enabled(on):
        watcher.enabled = on
        tray.setIcon(icon("green" if on else "gray"))
        tray.setToolTip("SafeView: on" if on else "SafeView: off")
        if not on:
            hide()

    def set_value(name, value):
        setattr(watcher, name, value)
        saved.setValue(name, value)

    def checkbox(title, checked, action):
        item = menu.addAction(title)
        item.setCheckable(True)
        item.setChecked(checked)
        item.toggled.connect(action)

    def choices(title, name, options):
        sub = menu.addMenu(title)
        group = QActionGroup(sub)
        for label, value in options:
            item = sub.addAction(label)
            item.setCheckable(True)
            item.setChecked(getattr(watcher, name) == value)
            item.triggered.connect(lambda _, v=value: set_value(name, v))
            group.addAction(item)

    checkbox("Protection on", True, set_enabled)
    choices("Sensitivity", "threshold", [("High", 0.25), ("Normal", 0.35), ("Low", 0.5)])
    choices("Keep blur for", "hold", [("1 second", 1), ("2 seconds", 2), ("3 seconds", 3), ("6 seconds", 6), ("10 seconds", 10)])
    checkbox("Strict mode (kissing, covered bodies)", watcher.strict,
             lambda on: set_value("strict", on))
    checkbox("Test mode (blur faces)", watcher.test_mode,
             lambda on: set_value("test_mode", on))
    menu.addSeparator()
    menu.addAction("Quit").triggered.connect(app.quit)
    tray.setContextMenu(menu)
    tray.show()
    tray.showMessage("SafeView", "Starting. Look for the green square near the clock.")

    watcher.show_blur.connect(show)
    watcher.hide_blur.connect(hide)
    watcher.quit_app.connect(app.quit)
    watcher.start()
    app.exec()
    unmute()


if __name__ == "__main__":
    main()
