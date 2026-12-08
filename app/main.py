# Boot file: opens the printer display straight away.
# Hold A while the board starts (Reset or Home) to get the normal launcher menu instead.
#
# Adapted from firmware/main.py of https://github.com/pimoroni/tufty2350
# Copyright (c) 2026 Pimoroni Ltd, MIT License (see LICENSE-pimoroni).
import time

want_menu = False
end = time.ticks_add(time.ticks_ms(), 400)
while time.ticks_diff(end, time.ticks_ms()) > 0:
    badge.poll()
    if badge.held(BUTTON_A) or badge.pressed(BUTTON_A):
        want_menu = True
    time.sleep_ms(20)

if want_menu:
    app_to_launch = launch("/system/apps/menu")
else:
    app_to_launch = "/system/apps/printdeck"

# Stopping in Thonny can cause launch("/system/apps/menu") to return None
if app_to_launch is not None:

    # Don't pass button presses into the newly launched app
    while badge.pressed() or badge.held() or badge.released():
        badge.poll()

    launch(app_to_launch)

# Catch any exit and reset back to the launcher
reset()
