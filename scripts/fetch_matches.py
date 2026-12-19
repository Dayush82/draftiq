import requests
import json


data_url = "https://api.opendota.com/api/explorer"

query = """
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

response = requests.get(data_url, params={"sql": query})
response.raise_for_status()  # Raise an error if the request was unsuccessful
matches = response.json()["rows"]

with open("data/matches.json", "w", encoding="utf-8") as out:
    out.write(json.dumps(matches))

print(f"saved {len(matches)} matches")
