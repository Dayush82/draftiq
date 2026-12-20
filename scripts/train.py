import json

def load_matches():
    with open("data/matches.json", "r", encoding="utf-8") as f:
        matches = json.load(f)
    return matches

def split_matches(matches):
    length = len(matches)
    train_end = int(length*0.7)
    validation_end = train_end + int(length*0.1)
    training = matches[:train_end]
   
    validation = matches[train_end :  validation_end]
    test = matches[validation_end:]

    return training, validation, test

def counter_difference(radiant_counter, dire_counter):
    return radiant_counter - dire_counter

def synergy_difference(radiant_synergy, dire_synergy):
    return radiant_synergy - dire_synergy

def team_difference(counter_diff, synergy_diff):
    return counter_diff + synergy_diff

matches = load_matches()
training, validation, test = split_matches(matches)

print(f"training: {len(training)}, validation: {len(validation)}, test: {len(test)}")
