import random
import time
import pyautogui

# ---------------------------
# CONFIG
# ---------------------------
MISTAKE_RATE = 0.02   # increased to ~2% for more mistakes
PAUSE_RATE = 0.05      # 5% chance of thinking pause
SPACE_PAUSE_MIN = 0.05  # random pause after inline space
SPACE_PAUSE_MAX = 0.12

# Delay per indentation space/tab (seconds)
INDENT_DELAY_MIN = 0.03
INDENT_DELAY_MAX = 0.1

# nearby key errors for realism
NEARBY_KEYS = {
    "a": "qs", "s": "adw", "d": "sfe", "f": "drg", "g": "fht",
    "h": "gju", "j": "hki", "k": "jl", "l": "k;",
    "q": "wa", "w": "qe", "e": "wr", "r": "et", "t": "ry",
    "y": "tu", "u": "yi", "i": "uo", "o": "ip", "p": "o",
    "n": "bm", "m": "n"
}

# ---------------------------
# HELPERS
# ---------------------------


def human_delay(prev_char, next_char):
    """Generate human-like delay between keystrokes"""
    delay = random.uniform(0.02, 0.04)  # fast typing

    if next_char == " ":
        delay += random.uniform(0.12, 0.25)
    if next_char in [".", ",", ";", ":", ")", "(", "{", "}", "[", "]"]:
        delay += random.uniform(0.2, 0.4)
    if next_char == "\n":
        delay += random.uniform(0.6, 1.2)
    if random.random() < PAUSE_RATE:
        delay += random.uniform(0.5, 1.5)
    return delay


def maybe_make_mistake(char):
    """Sometimes inject a typo and fix it"""
    if random.random() < MISTAKE_RATE and char.isalpha():
        if char.lower() in NEARBY_KEYS:
            return random.choice(NEARBY_KEYS[char.lower()])
    return None


def type_like_human(text):
    prev_char = None
    i = 0
    while i < len(text):
        char = text[i]

        # Handle newline + indentation
        if char == "\n":
            pyautogui.press("space")
            pyautogui.typewrite("\n")
            time.sleep(0.07)

            # Kill auto-indent safely
            pyautogui.press("space")
            pyautogui.hotkey("command", "backspace")
            time.sleep(random.uniform(0.1, 0.25))

            time.sleep(human_delay(prev_char, char))
            prev_char = char

            # Type indentation individually with delay
            j = i + 1
            while j < len(text) and text[j] in [" ", "\t"]:
                pyautogui.typewrite(text[j])
                time.sleep(random.uniform(INDENT_DELAY_MIN, INDENT_DELAY_MAX))
                j += 1
            i = j - 1

        else:
            # Maybe mistake
            mistake = maybe_make_mistake(char)
            if mistake:
                pyautogui.typewrite(mistake)
                time.sleep(random.uniform(0.05, 0.1))
                pyautogui.press("backspace")
                time.sleep(random.uniform(0.2, 0.35))

            # Type actual char
            pyautogui.typewrite(char)
            time.sleep(human_delay(prev_char, char))

            # Add small random pause after inline space (not indent)
            if char == " ":
                time.sleep(random.uniform(SPACE_PAUSE_MIN, SPACE_PAUSE_MAX))

            prev_char = char

        i += 1


# ---------------------------
# DEMO
# ---------------------------
if __name__ == "__main__":
    demo_code = """def quicksort(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr)//2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quicksort(left) + middle + quicksort(right)

print("Sorted:", quicksort([3,6,8,10,1,2,1]))
"""

    print("⏳ Place your cursor where you want typing to begin... typing starts in 5 seconds!")
    time.sleep(5)
    type_like_human(demo_code)
