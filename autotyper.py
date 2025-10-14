import json
import os
import random
import threading
import time
from typing import Optional

import pyautogui


from pathlib import Path

# Use per-user Application Support so the packaged app can persist state
APP_SUPPORT = Path.home() / "Library" / "Application Support" / "AutoTyper"
APP_SUPPORT.mkdir(parents=True, exist_ok=True)
STATE_FILE = str(APP_SUPPORT / "typer_state.json")


class TypingState:
    def __init__(self):
        self.lock = threading.Lock()
        self.status = "idle"  # idle | running | paused | terminated
        self.mode = "slow"  # fast | slow
        self.position = 0  # current index in text
        self.total = 0
        self.updated_at = time.time()
        self.message = ""

    def to_dict(self):
        return {
            "status": self.status,
            "mode": self.mode,
            "position": self.position,
            "total": self.total,
            "text": getattr(self, '_text_preview', '')[:100000],
            "start_delay": getattr(self, '_start_delay', 0),
            "updated_at": self.updated_at,
            "message": self.message,
        }

    def save(self):
        with self.lock:
            self.updated_at = time.time()
            tmp_path = f"{STATE_FILE}.tmp"
            with open(tmp_path, "w") as f:
                json.dump(self.to_dict(), f)
            os.replace(tmp_path, STATE_FILE)


class AutoTyper:
    def __init__(self):
        self.thread: Optional[threading.Thread] = None
        self.stop_event = threading.Event()
        self.pause_event = threading.Event()  # when set -> paused
        self.state = TypingState()
        self.text: str = ""

    # -------- Speed Profiles --------
    def _human_delay(self, next_char: str, mode: str) -> float:
        if mode == "slow":
            delay = random.uniform(0.03, 0.06)
            if next_char == " ":
                delay += random.uniform(0.2, 0.35)
            if next_char in [".", ",", ";", ":", ")", "(", "{", "}", "[", "]"]:
                delay += random.uniform(0.4, 0.7)
            if next_char == "\n":
                delay += random.uniform(1.0, 2.0)
            if random.random() < 0.1:
                delay += random.uniform(0.7, 2.0)
            return delay
        else:
            delay = random.uniform(0.02, 0.04)
            if next_char == " ":
                delay += random.uniform(0.12, 0.25)
            if next_char in [".", ",", ";", ":", ")", "(", "{", "}", "[", "]"]:
                delay += random.uniform(0.2, 0.4)
            if next_char == "\n":
                delay += random.uniform(0.6, 1.2)
            if random.random() < 0.05:
                delay += random.uniform(0.5, 1.5)
            return delay

    def _maybe_mistake(self, char: str, mode: str) -> Optional[str]:
        NEARBY_KEYS = {
            "a": "qs", "s": "adw", "d": "sfe", "f": "drg", "g": "fht",
            "h": "gju", "j": "hki", "k": "jl", "l": "k;",
            "q": "wa", "w": "qe", "e": "wr", "r": "et", "t": "ry",
            "y": "tu", "u": "yi", "i": "uo", "o": "ip", "p": "o",
            "n": "bm", "m": "n"
        }
        mistake_rate = 0.07 if mode == "slow" else 0.02
        if random.random() < mistake_rate and char.isalpha():
            if char.lower() in NEARBY_KEYS:
                return random.choice(NEARBY_KEYS[char.lower()])
        return None

    # -------- Control API --------
    def is_active(self) -> bool:
        return self.thread is not None and self.thread.is_alive()

    def start(self, text: str, mode: str, start_delay: int = 0) -> bool:
        if self.is_active():
            return False
        # Normalize line endings to avoid typing both \r and \n (which creates blank lines)
        self.text = text.replace("\r\n", "\n").replace("\r", "\n")
        self.state.mode = mode if mode in ("fast", "slow") else "slow"
        # store a copy of the text in the state (preview) so the web UI can show it
        # keep a bounded size to avoid writing huge files
        self.state._text_preview = self.text
        # store start delay in seconds (bounded)
        try:
            sd = int(start_delay)
        except Exception:
            sd = 0
        sd = max(0, min(30, sd))
        self.state._start_delay = sd
        self._start_delay = sd
        self.state.position = 0
        self.state.total = len(self.text)
        self.state.status = "running"
        self.state.message = ""
        self.state.save()

        self.stop_event.clear()
        self.pause_event.clear()
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        return True

    def pause(self) -> None:
        if self.is_active():
            self.pause_event.set()
            self.state.status = "paused"
            self.state.save()

    def resume(self) -> None:
        if self.is_active():
            self.pause_event.clear()
            self.state.status = "running"
            self.state.save()

    def terminate(self) -> None:
        if self.is_active():
            self.stop_event.set()
            self.pause_event.clear()
            self.thread.join(timeout=3)
        self.thread = None
        self.state.status = "idle"
        self.state.message = "Terminated"
        self.state.save()

    # -------- Worker --------
    def _run(self) -> None:
        i = self.state.position
        # initial start delay (allow stop during countdown)
        start_delay = getattr(self, '_start_delay', 0)
        if start_delay:
            waited = 0.0
            interval = 0.1
            while waited < start_delay and not self.stop_event.is_set():
                time.sleep(interval)
                waited += interval
        while i < len(self.text) and not self.stop_event.is_set():
            # read the current mode from state so UI can change speed live
            mode = self.state.mode
            if self.pause_event.is_set():
                time.sleep(0.1)
                continue

            char = self.text[i]

            # Handle newline + indentation sequence similar to local scripts
            if char == "\n":
                pyautogui.press("space")
                pyautogui.typewrite("\n")
                time.sleep(0.1 if mode == "slow" else 0.07)

                pyautogui.press("space")
                pyautogui.hotkey("command", "backspace")
                time.sleep(random.uniform(0.13, 0.3) if mode ==
                           "slow" else random.uniform(0.1, 0.25))

                time.sleep(self._human_delay("\n", mode))

                # manual indentation of following spaces/tabs
                j = i + 1
                while j < len(self.text) and self.text[j] in [" ", "\t"] and not self.stop_event.is_set():
                    if self.pause_event.is_set():
                        break
                    pyautogui.typewrite(self.text[j])
                    time.sleep(random.uniform(0.03, 0.1))
                    j += 1
                i = j - 1
            else:
                mistake = self._maybe_mistake(char, mode)
                if mistake:
                    pyautogui.typewrite(mistake)
                    time.sleep(random.uniform(0.08, 0.15) if mode ==
                               "slow" else random.uniform(0.05, 0.1))
                    pyautogui.press("backspace")
                    time.sleep(random.uniform(0.27, 0.45) if mode ==
                               "slow" else random.uniform(0.2, 0.35))

                pyautogui.typewrite(char)
                time.sleep(self._human_delay(char, mode))

                if char == " ":
                    if mode == "slow":
                        time.sleep(random.uniform(0.08, 0.2))
                    else:
                        time.sleep(random.uniform(0.05, 0.12))

            i += 1
            self.state.position = i
            self.state.save()

        if not self.stop_event.is_set():
            self.state.status = "idle"
            self.state.message = "Completed"
        else:
            self.state.status = "idle"
            self.state.message = "Terminated"
        self.state.save()


# Singleton instance used by Flask app
autotyper = AutoTyper()
