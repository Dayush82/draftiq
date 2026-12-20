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


print(f"loaded {len(matches)} matches")
print(f"first match: {matches[0]}")

synergies = load_stratz_synergies()
counters = load_stratz_counters()

synergy_weights = [0, 0.1, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1]

counter_weights = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]

results = []
for counter_weight in counter_weights:
    for synergy_weight in synergy_weights:
        correct_guesses = 0
        for match in matches:
            radiant_score = score_team(match['radiant_team'], match['dire_team'], counters, synergies, synergy_weight, counter_weight)
            dire_score = score_team(match['dire_team'], match['radiant_team'], counters, synergies, synergy_weight, counter_weight)

            expected_winner = "Radiant" if radiant_score > dire_score else "Dire"

            guess_result = guess(match, expected_winner)
            if guess_result:
                correct_guesses += 1

        results.append((correct_guesses, counter_weight, synergy_weight))

results.sort(reverse=True)
print("Best 15 combinations:")
for correct_guesses, counter_weight, synergy_weight in results[:15]:
    print(f"counters x{counter_weight}, synergies x{synergy_weight}: {correct_guesses}/{len(matches)} ({(correct_guesses / len(matches)) * 100:.2f}%)")
