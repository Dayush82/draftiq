import requests
import json

data_url = "https://api.opendota.com/api/heroes"

response = requests.get(data_url)
response.raise_for_status()  # Raise an error if the request was unsuccessful
data = response.json()
with open("data/opendota_heroes.json", "w", encoding="utf-8") as out:
    out.write(json.dumps(data, indent=4))