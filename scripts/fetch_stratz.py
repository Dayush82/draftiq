"""Download data from STRATZ. Say which data you want:

python scripts/fetch_stratz.py matchups   -> data/stratz_matchups.json (about 5 minutes)
"""

import json
import os
import sys
import time

import dotenv
import requests

from draftiq.data import load_heroes

dotenv.load_dotenv()
STRATZ_TOKEN = os.getenv("STRATZ_TOKEN")
API_URL = "https://api.stratz.com/graphql"

MATCHUPS_QUERY = """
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

ROLES_QUERY = """
    {
        constants {
            heroes {
                id
                displayName
                roles {
                    roleId
                    level
                }
            }
        }
    }
    """


def send_query(query):
    """Send one query to STRATZ and return the answer."""
    response = requests.post(API_URL, headers={
        "User-Agent": "STRATZ_API",
        "Authorization": f"Bearer {STRATZ_TOKEN}"
    }, json={"query": query})
    response.raise_for_status()  # Stop here, so an error never overwrites good data
    return response.json()


def fetch_matchups():
    matchups = {}
    for hero_id in load_heroes():
        print("Fetching id:", hero_id)
        matchups[hero_id] = send_query(MATCHUPS_QUERY.replace("HeroId", str(hero_id)))
        time.sleep(2)
    with open("data/stratz_matchups.json", "w", encoding="utf-8") as out:
        out.write(json.dumps(matchups, indent=4))
def fetch_roles():
    
    
    roles = send_query(ROLES_QUERY)

    with open("data/stratz_roles.json", "w", encoding="utf-8") as out:
        out.write(json.dumps(roles, indent=4))


COMMANDS = {"matchups": fetch_matchups, "roles": fetch_roles}

if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in COMMANDS:
        sys.exit(f"Choose one: {', '.join(COMMANDS)}")
    COMMANDS[sys.argv[1]]()
