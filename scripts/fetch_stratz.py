import dotenv
import os
import requests
from draftiq.data import load_heroes
import time
import json


matchup = {}

dotenv.load_dotenv()
STRATZ_TOKEN = os.getenv("STRATZ_TOKEN")

data_url = "https://api.stratz.com/graphql"
heroes = load_heroes()
request_payload = """
    {
        heroStats {
         heroVsHeroMatchup(heroId: HeroId){
            advantage{
                with
                {
                    heroId2, matchCount, winCount, synergy
                }
                vs
                {
                    heroId2, matchCount, winCount, synergy
                }
            }
         }
        }
    }
    """
for i in heroes:
    


    response = requests.post(data_url, headers={
    "User-Agent": "STRATZ_API",
    "Authorization": f"Bearer {STRATZ_TOKEN}"
    }, json={"query": request_payload.replace("HeroId", str(i))})
    matchup[i] = response.json()
    time.sleep(2)

with open("data/stratz_matchups.json", "w", encoding="utf-8") as out:
        out.write(json.dumps(matchup, indent=4)) 


print(response.status_code)
print(response.json())
