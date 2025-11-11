import ctypes
import win32api

class WindowsIdleDetector:
    def __init__(self, threshold_seconds=120):
        self.threshold = threshold_seconds

    def get_idle_time(self):
        class LASTINPUTINFO(ctypes.Structure):
            _fields_ = [('cbSize', ctypes.c_uint), ('dwTime', ctypes.c_uint)]
        lii = LASTINPUTINFO()
        lii.cbSize = ctypes.sizeof(LASTINPUTINFO)
        ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lii))
        millis = win32api.GetTickCount() - lii.dwTime
        return millis / 1000


    def is_idle(self):
        return self.get_idle_time() > self.threshold