# Print progress on a Tufty 2350

A MicroPython app for the [Pimoroni Tufty 2350](https://shop.pimoroni.com/products/tufty-2350) that shows the live
progress of a Bambu Lab printer: percentage, time left, layer, temperatures and stage, drawn as a small printer
chamber that fills up as the print grows. The progress bar turns red when Bambuddy reports an error on the printer.

The status comes from [Bambuddy](https://github.com/maziggy/bambuddy), a self-hosted server for Bambu Lab printers,
over Wi-Fi. The app reads `GET /api/v1/printers/<id>/status` every 10 seconds.

## What you need

- A Tufty 2350 with Pimoroni's stock firmware
- A Bambuddy server on the same network, and an API key from it
- Your Bambu printers added in Bambuddy

## Install

1. Double-tap RESET on the back of the Tufty: it mounts as a USB disk.
2. Copy `app/printdeck/` into the disk's `apps` folder.
3. To open the printer view at boot, keep a copy of the disk's `main.py`, then replace it with `app/main.py`. Without
   this step, start PrintDeck from the launcher like any other app.
4. Add to `secrets.py` on the disk, next to the Wi-Fi settings:

   ```python
   BAMBUDDY_URL = "http://<bambuddy-host>:8000"
   BAMBUDDY_KEY = "<your Bambuddy API key>"
   PRINTERS = [(1, "A1"), (2, "P1S")]   # Bambuddy printer id, name shown on screen
   ```

5. Eject the disk and press RESET.

## Use

- Up / down: switch between the printers listed in `PRINTERS`.
- With `app/main.py` installed, hold A while the board starts to get Pimoroni's launcher instead.

## Licence

MIT, see `LICENSE`. `app/main.py` is adapted from Pimoroni's
[tufty2350](https://github.com/pimoroni/tufty2350) firmware, MIT, Copyright (c) 2026 Pimoroni Ltd: see `LICENSE-pimoroni`.
