import dotenv
import os
import requests

dotenv.load_dotenv()
STRATZ_TOKEN = os.getenv("STRATZ_TOKEN")

data_url = "https://api.stratz.com/graphql"

response = requests.post(data_url, headers={"User-Agent": "STRATZ_API", "Authorization": f"Bearer {STRATZ_TOKEN}"})
print(response.status_code)