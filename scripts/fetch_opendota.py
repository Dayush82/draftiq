"""Download data from OpenDota. Say which data you want:

python scripts/fetch_opendota.py heroes     -> data/opendota_heroes.json
python scripts/fetch_opendota.py matchups   -> data/opendota_matchups.json (about 5 minutes)
python scripts/fetch_opendota.py matches    -> data/matches.json
python scripts/fetch_opendota.py patch      -> data/matches_patch.json (11 slices, Dec 9 - Dec 19, about 5 minutes)
python scripts/fetch_opendota.py new        -> data/matches_new.json (5 slices, Dec 19 evening - Dec 21)
"""

import json
import sys
import time

import requests

from draftiq.data import load_heroes

API_URL = "https://api.opendota.com/api"

MATCHES_QUERY = """
    SELECT match_id, radiant_team, dire_team, radiant_win, avg_rank_tier
    FROM public_matches
    WHERE avg_rank_tier is not null
    AND match_id IS NOT NULL
    AND radiant_team IS NOT NULL
    AND dire_team IS NOT NULL
    AND radiant_win IS NOT NULL
    AND match_id BETWEEN {start} AND {end}
    AND lobby_type = 7
    AND game_mode = 22
    LIMIT 20000
"""


def fetch_heroes():
    response = requests.get(f"{API_URL}/heroes")
    response.raise_for_status()  # Raise an error if the request was unsuccessful
    with open("data/opendota_heroes.json", "w", encoding="utf-8") as out:
        out.write(json.dumps(response.json(), indent=4))


def fetch_matchups():
    matchups = {}
    for hero_id in load_heroes():
        print("Fetching id:", hero_id)
        response = requests.get(f"{API_URL}/heroes/{hero_id}/matchups")
        response.raise_for_status()
        matchups[hero_id] = response.json()
        time.sleep(2)
    with open("data/opendota_matchups.json", "w", encoding="utf-8") as out:
        out.write(json.dumps(matchups, indent=4))


def fetch_slice(start: int, end: int) -> list[dict]:
    query = MATCHES_QUERY.format(start=start, end=end)
    for attempt in range(5):
        response = requests.get(f"{API_URL}/explorer", params={"sql": query})
        if response.status_code != 429:  # 429 = too many requests: wait and try again
            break
        print("OpenDota says too many requests, waiting 60 s")
        time.sleep(60)
    response.raise_for_status()
    return response.json()["rows"]


def fetch_matches():
    matches = fetch_slice(9153900000, 9154000000)
    with open("data/matches.json", "w", encoding="utf-8") as out:
        out.write(json.dumps(matches))
    print(f"saved {len(matches)} matches")


# Patch 7.42 (Dec 9) until the STRATZ download (Dec 19 14:46): one slice of 100,000 ids per day.
# 9130000000 = Dec 9 about 13:00, 9154100000 = Dec 19 about 11:00 (checked with /publicMatches).
PATCH_SLICE_STARTS = range(9130000000, 9154000001, 2400000)


# After the STRATZ download (Dec 19 14:46): clean matches for the final test.
# 9155000000 = Dec 19 evening, 9159000000 = Dec 21 morning.
NEW_SLICE_STARTS = range(9155000000, 9159000001, 1000000)


def fetch_slices(slice_starts, file_path: str):
    matches = []
    for start in slice_starts:
        rows = fetch_slice(start, start + 100000)
        print(f"{start}: {len(rows)} matches")
        matches.extend(rows)
        time.sleep(20)
    with open(file_path, "w", encoding="utf-8") as out:
        out.write(json.dumps(matches))
    print(f"saved {len(matches)} matches to {file_path}")


def fetch_patch_matches():
    fetch_slices(PATCH_SLICE_STARTS, "data/matches_patch.json")


def fetch_new_matches():
    fetch_slices(NEW_SLICE_STARTS, "data/matches_new.json")


COMMANDS = {"heroes": fetch_heroes, "matchups": fetch_matchups, "matches": fetch_matches,
            "patch": fetch_patch_matches, "new": fetch_new_matches}

if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in COMMANDS:
        sys.exit(f"Choose one: {', '.join(COMMANDS)}")
    COMMANDS[sys.argv[1]]()
