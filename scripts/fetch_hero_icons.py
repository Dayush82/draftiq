"""Download the official hero portrait for every hero into data/hero_icons/<id>.png.

These are the reference pictures ("the album") that screenshot crops get matched against.
Source: Valve's Steam CDN, the same art as the in-game top bar.
"""

import json
import time
from pathlib import Path

import requests

ICON_URL = "https://cdn.cloudflare.steamstatic.com/apps/dota2/images/dota_react/heroes/{}.png"
OUT_DIR = Path("data/hero_icons")

OUT_DIR.mkdir(parents=True, exist_ok=True)
heroes = json.loads(Path("data/opendota_heroes.json").read_text())

failed = []
for hero in heroes:
    out_file = OUT_DIR / f"{hero['id']}.png"
    if out_file.exists():  # already downloaded on an earlier run
        continue
    short_name = hero["name"].removeprefix("npc_dota_hero_")
    try:
        response = requests.get(ICON_URL.format(short_name), timeout=30)
    except requests.RequestException as error:
        failed.append((hero["id"], hero["localized_name"], type(error).__name__))
        continue
    if response.status_code != 200:
        failed.append((hero["id"], hero["localized_name"], response.status_code))
        continue
    out_file.write_bytes(response.content)
    time.sleep(0.2)

print(f"saved {len(heroes) - len(failed)}/{len(heroes)} icons to {OUT_DIR}")
for hero_id, name, status in failed:
    print(f"FAILED {hero_id} {name}: {status}")
