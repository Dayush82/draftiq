"""Download data from OpenDota. Say which data you want:

python scripts/fetch_opendota.py heroes     -> data/opendota_heroes.json
python scripts/fetch_opendota.py matchups   -> data/opendota_matchups.json (about 5 minutes)
python scripts/fetch_opendota.py matches    -> data/matches.json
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
    AND match_id BETWEEN 9153900000 AND 9154000000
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


def fetch_matches():
    response = requests.get(f"{API_URL}/explorer", params={"sql": MATCHES_QUERY})
    response.raise_for_status()
    matches = response.json()["rows"]
    with open("data/matches.json", "w", encoding="utf-8") as out:
        out.write(json.dumps(matches))
    print(f"saved {len(matches)} matches")


COMMANDS = {"heroes": fetch_heroes, "matchups": fetch_matchups, "matches": fetch_matches}

if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in COMMANDS:
        sys.exit(f"Choose one: {', '.join(COMMANDS)}")
    COMMANDS[sys.argv[1]]()
