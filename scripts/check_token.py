import dotenv
import os

dotenv.load_dotenv()
STRATZ_TOKEN = os.getenv("STRATZ_TOKEN")

print(STRATZ_TOKEN is not None).