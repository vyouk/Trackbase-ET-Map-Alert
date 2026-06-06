#!/usr/bin/env python3
"""
minas_watch.py — Alerts you when a specific map starts on an Enemy Territory
server tracked by trackbase.net.

It polls the server's status page, reads the "Current map:" field, and fires
an alert the moment that map matches your keyword (default: "minas").

Setup (once):
    pip install requests beautifulsoup4
    # optional, for desktop pop-up notifications:
    pip install plyer

Run:
    python3 minas_watch.py
"""

import time
import sys
import subprocess
import requests
from bs4 import BeautifulSoup

# ----------------------------- CONFIG ---------------------------------------
SERVER_URL    = "https://et.trackbase.net/server/farecruiting"
# Case-insensitive substrings to watch for. Each matches any version,
# e.g. "minas" -> "Minas Tirith FP 3", "river port" -> "River Port Beta 1".
MAP_KEYWORDS  = ["minas", "river"]
POLL_SECONDS  = 60        # how often to check. Be polite; 60s is plenty.

# --- Alert toggles: turn on whichever you want ---
ALERT_TERMINAL_BELL  = True    # beeps your terminal + prints a banner
ALERT_DESKTOP_POPUP  = True    # needs `pip install plyer`
ALERT_NTFY           = False   # phone push via ntfy.sh (no account needed)
NTFY_TOPIC           = "minas_tirith"  # pick a unique string; subscribe in the ntfy app
ALERT_RUN_COMMAND    = False   # run a shell command on alert (e.g. open the server)
RUN_COMMAND          = 'echo "Minas is live"'  # customize freely
# ----------------------------------------------------------------------------

HEADERS = {"User-Agent": "minas-watch/1.0 (personal map alert script)"}


def matched_keyword(map_name):
    """Return the first watched keyword found in map_name, else None."""
    if not map_name:
        return None
    low = map_name.lower()
    for kw in MAP_KEYWORDS:
        if kw.lower() in low:
            return kw
    return None


def fetch_html(url):
    r = requests.get(url, headers=HEADERS, timeout=20)
    r.raise_for_status()
    return r.text


def parse_current_map(html):
    """Return the 'Current map:' value, or None if it can't be found."""
    soup = BeautifulSoup(html, "html.parser")
    for cell in soup.find_all(["td", "th"]):
        label = cell.get_text(strip=True).rstrip(":").strip().lower()
        if label == "current map":
            nxt = cell.find_next_sibling(["td", "th"])
            if nxt:
                txt = nxt.get_text(" ", strip=True)
                if txt:
                    return txt
    return None


def fire_alerts(map_name):
    msg = f"{map_name} is now playing on F|A Recruiting!"
    print("\n" + "=" * 60)
    print("  >>> MAP ALERT:", msg)
    print("=" * 60 + "\n")

    if ALERT_TERMINAL_BELL:
        # Ring the bell a few times
        for _ in range(5):
            sys.stdout.write("\a")
            sys.stdout.flush()
            time.sleep(0.4)

    if ALERT_DESKTOP_POPUP:
        try:
            from plyer import notification
            notification.notify(title="ET Map Alert", message=msg, timeout=15)
        except Exception as e:
            print(f"[desktop popup skipped: {e}]")

    if ALERT_NTFY:
        try:
            requests.post(
                f"https://ntfy.sh/{NTFY_TOPIC}",
                data=msg.encode("utf-8"),
                headers={"Title": "ET Map Alert", "Tags": "video_game", "Priority": "high"},
                timeout=10,
            )
        except Exception as e:
            print(f"[ntfy push failed: {e}]")

    if ALERT_RUN_COMMAND:
        try:
            subprocess.Popen(RUN_COMMAND, shell=True)
        except Exception as e:
            print(f"[command failed: {e}]")


def main():
    print(f"Watching {SERVER_URL}")
    print(f"Looking for maps containing: {MAP_KEYWORDS}  (checking every {POLL_SECONDS}s)")
    print("Press Ctrl+C to stop.\n")

    prev_match = None
    while True:
        try:
            current = parse_current_map(fetch_html(SERVER_URL))
            ts = time.strftime("%H:%M:%S")

            if current is None:
                print(f"[{ts}] Could not read current map (page layout may have changed).")
            else:
                print(f"[{ts}] Current map: {current}")
                current_match = matched_keyword(current)
                # Fire when we move INTO a watched map that we weren't already on.
                # Tracking the matched keyword (not just yes/no) means a direct
                # Minas -> River Port switch still triggers.
                if current_match is not None and current_match != prev_match:
                    fire_alerts(current)
                prev_match = current_match

        except requests.RequestException as e:
            print(f"[{time.strftime('%H:%M:%S')}] Network error (will retry): {e}")
        except Exception as e:
            print(f"[{time.strftime('%H:%M:%S')}] Unexpected error (will retry): {e}")

        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped.")
