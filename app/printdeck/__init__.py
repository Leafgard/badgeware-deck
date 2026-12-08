# PrintDeck: live print progress on a Badgeware Tufty 2350, drawn as a tiny printer chamber.
# Source: Bambuddy (self-hosted server for Bambu Lab printers), GET /api/v1/printers/<id>/status.
#
# Runs on the Tufty 2350 firmware (tested 2026-11-17 with a Bambu Lab P1S and A1). Uses the same Badgeware
# calls as Pimoroni's iss_tracker example (badge, screen, color, wifi, requests, run).
#
# Setup on the badge: add to /secrets.py next to the Wi-Fi settings
#   BAMBUDDY_URL = "http://192.168.x.x:8000"
#   BAMBUDDY_KEY = "..."        (never commit this file)
#   PRINTERS = [(1, "A1"), (2, "P1S")]
import secrets

import requests
import wifi

badge.mode(HIRES)
screen.font = font.sins

URL = getattr(secrets, "BAMBUDDY_URL", "")
KEY = getattr(secrets, "BAMBUDDY_KEY", "")
PRINTERS = getattr(secrets, "PRINTERS", [(1, "PRINTER")])
POLL_S = 10

ORANGE = color.rgb(250, 104, 49)
WHITE = color.rgb(236, 238, 240)
GREY = color.rgb(120, 126, 134)
DIM = color.rgb(44, 48, 54)
BLACK = color.rgb(9, 10, 13)
PART = color.rgb(228, 228, 230)
BLUE = color.rgb(70, 170, 255)

current = 0            # index in PRINTERS
status = None          # last status dict, None until the first answer
error = ""
last_poll = None

# seven segment digits for the big percentage: segments a..g as (x, y, w, h) in a 5x9 cell
SEG = {"a": (1, 0, 3, 1), "b": (4, 1, 1, 3), "c": (4, 5, 1, 3), "d": (1, 8, 3, 1), "e": (0, 5, 1, 3),
       "f": (0, 1, 1, 3), "g": (1, 4, 3, 1)}
DIGITS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgecd",
          "7": "abc", "8": "abcdefg", "9": "abfgcd", "-": "g"}


def big_number(text, x, y, unit):
    for ch in text:
        for s in DIGITS.get(ch, ""):
            sx, sy, sw, sh = SEG[s]
            screen.rectangle(x + sx * unit, y + sy * unit, sw * unit, sh * unit)
        x += 6 * unit
    return x


def poll():
    """Ask Bambuddy for the current printer. Blocks for the time of one HTTP request."""
    global status, error, last_poll
    last_poll = badge.ticks
    try:
        r = requests.get(f"{URL}/api/v1/printers/{PRINTERS[current][0]}/status", headers={"X-API-Key": KEY})
        status = r.json()
        error = ""
    except (OSError, ValueError) as e:
        error = "no answer"


def label(title, value, x, y):
    screen.pen = GREY
    screen.text(title, x, y)
    screen.pen = WHITE
    screen.text(value, x, y + 11)


def draw_chamber(progress, printing, moving=None):
    x0, y0, w, h = 8, 34, 204, 162
    screen.pen = color.rgb(22, 20, 19)
    screen.rectangle(x0, y0, w, h)
    screen.pen = color.rgb(60, 64, 70)
    screen.rectangle(x0 + 14, y0, 3, h - 18)
    screen.rectangle(x0 + w - 17, y0, 3, h - 18)
    bed_y = y0 + h - 20
    screen.pen = color.rgb(34, 36, 40)
    screen.rectangle(x0 + 10, bed_y, w - 20, 6)
    screen.pen = BLUE
    for i in range(5):
        screen.rectangle(x0 + 32 + i * 30, bed_y + 9, 10, 3)
    # the part: a plus sign that grows with the progress
    full, cx = 96, x0 + w // 2
    done = int(full * progress / 100)
    for y in range(done):
        half = 46 if full // 3 < y < 2 * full // 3 else 16
        screen.pen = PART if y % 2 else color.rgb(214, 214, 216)
        screen.rectangle(cx - half, bed_y - y - 1, 2 * half, 1)
    top = bed_y - done
    # gantry and tool head; the head sweeps left and right while printing
    sweep = 0
    if printing if moving is None else moving:
        t = (badge.ticks // 20) % 120
        sweep = (t if t < 60 else 120 - t) - 30
    screen.pen = color.rgb(92, 96, 104)
    screen.rectangle(x0, top - 34, w, 4)
    hx = cx + sweep
    screen.pen = color.rgb(28, 30, 34)
    screen.rectangle(hx - 12, top - 44, 24, 32)
    screen.pen = ORANGE
    screen.rectangle(hx - 5, top - 38, 10, 10)
    screen.rectangle(hx - 2, top - 12, 4, 6)
    if printing:
        screen.rectangle(cx - 16, top - 1, 32, 1)


def update():
    global current, status, last_poll

    if badge.pressed(BUTTON_UP) or badge.pressed(BUTTON_DOWN):
        step = -1 if badge.pressed(BUTTON_UP) else 1
        current = (current + step) % len(PRINTERS)
        status, last_poll = None, None

    screen.pen = BLACK
    screen.clear()
    name = PRINTERS[current][1]

    if not wifi.connect():
        draw_busy(name, "WI-FI", secrets.WIFI_SSID[:12], "STATUS", "joining" + "." * ((badge.ticks // 400) % 4))
        return

    if last_poll is None or (badge.ticks - last_poll) / 1000 > POLL_S:
        poll()

    if status is None:
        draw_busy(name, "BAMBUDDY", "no answer" if error else "asking" + "." * ((badge.ticks // 400) % 4),
                  "WI-FI", "connected")
        return

    state = status.get("state", "")
    printing = state == "RUNNING"
    progress = status.get("progress") or 0
    temps = status.get("temperatures") or {}
    if state == "FINISH":
        progress = 100

    screen.pen = WHITE
    screen.text(f"{name}  {status.get('stg_cur_name') or state}", 10, 10)
    draw_chamber(progress, printing)

    screen.pen = ORANGE
    end = big_number(str(int(progress)), 224, 34, 5)
    screen.text("%", end + 2, 66)

    left = status.get("remaining_time") or 0
    label("LEFT", f"{left // 60}h {left % 60:02d}m", 226, 98)
    label("LAYER", f"{status.get('layer_num', 0)}/{status.get('total_layers', 0)}", 226, 132)
    label("NOZZLE", f"{int(temps.get('nozzle', 0))} C", 226, 166)

    screen.pen = DIM
    screen.rectangle(8, 208, 304, 22)
    screen.pen = color.rgb(220, 60, 50) if status.get("hms_errors") else ORANGE
    screen.rectangle(8, 208, int(304 * progress / 100), 22)
    screen.pen = BLACK
    screen.text(f"BED {int(temps.get('bed', 0))} C", 14, 214)
    if error:
        screen.pen = GREY
        screen.text(error, 240, 214)


def draw_busy(name, t1, v1, t2, v2):
    """Start-up screen in the same layout as the print screen: empty plate, head sweeping, dashes for the number."""
    screen.pen = WHITE
    screen.text(f"{name}  STARTING", 10, 10)
    draw_chamber(0, False, moving=True)
    screen.pen = DIM
    big_number("--", 224, 34, 5)
    label(t1, v1, 226, 98)
    label(t2, v2, 226, 132)
    # bottom bar: an orange block running left to right, like a progress bar that does not know the end yet
    screen.pen = DIM
    screen.rectangle(8, 208, 304, 22)
    x = (badge.ticks // 6) % (304 + 80) - 80
    x0, x1 = max(8, 8 + x), min(312, 8 + x + 80)
    if x1 > x0:
        screen.pen = ORANGE
        screen.rectangle(x0, 208, x1 - x0, 22)


run(update)
