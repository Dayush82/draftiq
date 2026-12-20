import json
from draftiq.engine import score_team
from draftiq.data import load_stratz_counters, load_stratz_synergies

def guess(match, expected_winner):
    if expected_winner == "Radiant" and match['radiant_win']:
        return True
    elif expected_winner == "Dire" and not match['radiant_win']:
        return True
    else:
        return False

    
with open("data/matches.json", "r", encoding="utf-8") as f:
    matches = json.load(f)

correct_guesses = 0

print(f"loaded {len(matches)} matches")
print(f"first match: {matches[0]}")

synergies = load_stratz_synergies()
counters = load_stratz_counters()

for match in matches:
    radiant_score = score_team(match['radiant_team'], match['dire_team'], counters, synergies)
    dire_score = score_team(match['dire_team'], match['radiant_team'], counters, synergies)

    expected_winner = "Radiant" if radiant_score > dire_score else "Dire"

    guess_result = guess(match, expected_winner)
    if guess_result:
        correct_guesses += 1

print(f"Correct guesses: {correct_guesses}/{len(matches)} ({(correct_guesses / len(matches)) * 100:.2f}%)")