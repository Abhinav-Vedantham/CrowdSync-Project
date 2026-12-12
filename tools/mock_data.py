"""Push random crowd data to Firebase so the app can be built without hardware.

Usage (Windows):
    set CROWDSYNC_DB_URL=https://YOUR-PROJECT-default-rtdb.REGION.firebasedatabase.app
    python mock_data.py              # updates venue_1 every 3 seconds
    python mock_data.py venue_2      # a different venue

It uses PATCH, so the venue's name, category and location are left untouched.
"""
import os
import random
import sys
import time

import requests

DB_URL = os.environ.get("CROWDSYNC_DB_URL", "").rstrip("/")
VENUE_ID = sys.argv[1] if len(sys.argv) > 1 else "venue_1"
INTERVAL_SECONDS = 3


def main():
    if not DB_URL:
        sys.exit("Set CROWDSYNC_DB_URL first (see the usage note at the top of this file).")

    url = f"{DB_URL}/venues/{VENUE_ID}.json"
    entries = 0
    exits = 0
    print(f"Pushing mock data to {url} (Ctrl+C to stop)")

    while True:
        entries += random.randint(0, 3)
        exits = min(entries, exits + random.randint(0, 2))
        payload = {
            "entryCount": entries,
            "exitCount": exits,
            "currentOccupancy": entries - exits,
            "queueLength": random.randint(0, 8),
            "lastUpdated": {".sv": "timestamp"},  # Firebase fills in the time
        }
        try:
            res = requests.patch(url, json=payload, timeout=10)
            print(res.status_code, f"{payload['currentOccupancy']} inside,",
                  f"{payload['queueLength']} in queue")
        except requests.RequestException as err:
            print("Request failed:", err)
        time.sleep(INTERVAL_SECONDS)


if __name__ == "__main__":
    main()
