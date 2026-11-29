import requests
import json
from draftiq.models import Hero
from draftiq.data import load_heroes
import time

hero = load_heroes()
matchup = {}

for i in hero:
    print("Fetching id:", i)
    data_url = f"https://api.opendota.com/api/heroes/{i}/matchups"
    response = requests.get(data_url)
    response.raise_for_status()  # Raise an error if the request was unsuccessful
    data = response.json()
    matchup[i] = data
    time.sleep(2)
    print(f"Fetching id: {i} finished")
    
with open("data/opendota_matchups.json", "w", encoding="utf-8") as out:
        out.write(json.dumps(matchup, indent=4)) 