import json
from draftiq.engine import score_team
from draftiq.data import load_stratz_counters, load_stratz_synergies,load_stratz_roles
from sklearn.linear_model import LogisticRegression
import joblib
def load_matches(file_path: str = "data/matches.json") -> list[dict]:
    with open(file_path, "r", encoding="utf-8") as f:
        matches = json.load(f)
    # sorted by match id = sorted by time, so the split puts the newest matches last
    return sorted(matches, key=lambda match: match["match_id"])

def split_matches(matches):
    length = len(matches)
    train_end = int(length*0.7)
    validation_end = train_end + int(length*0.1)
    training = matches[:train_end]
   
    validation = matches[train_end :  validation_end]
    test = matches[validation_end:]

    return training, validation, test

def calculate_counter_difference(radiant_counter, dire_counter):
    return radiant_counter - dire_counter

def calculate_synergy_difference(radiant_synergy, dire_synergy):
    return radiant_synergy - dire_synergy

def load_counters_synergies():
    synergies = load_stratz_synergies()
    counters = load_stratz_counters()
    return counters, synergies
def calculate_radiant_counter(match):
    radiant_score = score_team(match['radiant_team'], match['dire_team'], counters, {}, 1, 1)
    return radiant_score

def calculate_dire_counter(match):
    dire_score = score_team(match['dire_team'], match['radiant_team'], counters, {}, 1, 1)
    return dire_score

def calculate_radiant_synergy(match):
    radiant_score = score_team(match['radiant_team'], match['dire_team'], {}, synergies, 1, 1)
    return radiant_score

def calculate_dire_synergy(match):
    dire_score = score_team(match['dire_team'], match['radiant_team'], {}, synergies, 1, 1)
    return dire_score
ROLE_NAMES = ["CARRY", "DISABLER", "DURABLE", "ESCAPE", "INITIATOR", "NUKER", "PUSHER", "SUPPORT"]

def calculate_team_role(team, roles, role_name):
    level = 0
    for hero_id in team:
        level += roles[hero_id].get(role_name, 0)

    return level

def hero_slots(match, roles):
    hero_list = [0] * (max(roles) +1)

    for hero_id in roles:
        if hero_id in match['radiant_team']:
            hero_list[hero_id] +=1
        elif hero_id in match['dire_team']:
            hero_list[hero_id] -=1
    return hero_list

def build_data(matches, roles):
    

    X = []
    y = []
    for match in matches:
        radiant_counter = calculate_radiant_counter(match)
        dire_counter = calculate_dire_counter(match)
        radiant_synergy = calculate_radiant_synergy(match)
        dire_synergy = calculate_dire_synergy(match)
        hero_slot = hero_slots(match, roles)

        counter_diff = calculate_counter_difference(radiant_counter, dire_counter)
        synergy_diff = calculate_synergy_difference(radiant_synergy, dire_synergy)
        role_diffs = [calculate_team_role(match['radiant_team'], roles, role_name)
                      - calculate_team_role(match['dire_team'], roles, role_name)
                      for role_name in ROLE_NAMES]

        diff = [counter_diff, synergy_diff] + role_diffs + hero_slot
        X.append(diff)
        y.append(match["radiant_win"])
    return X, y


# train on patch 7.42 before the STRATZ download, test on clean matches played after it (leakage check)
matches = load_matches("data/matches_patch.json")
roles = load_stratz_roles()
counters, synergies = load_counters_synergies()
validation_start = int(len(matches) * 0.9)
training, validation = matches[:validation_start], matches[validation_start:]
test = load_matches("data/matches_new.json")


X, y = build_data(training, roles)
print(len(X), X[0])
print(len(y), y[0])

model = LogisticRegression(max_iter=1000)
model.fit(X,y)
print("counters", round(model.coef_[0][0], 4))
print("synergies", round(model.coef_[0][1], 4))
for role_name, weight in zip(ROLE_NAMES, model.coef_[0][2:]):
    print(role_name, round(weight, 4))

X_val, y_val = build_data(validation, roles)
print("validation", model.score(X_val, y_val))

X_test, y_test = build_data(test, roles)
print("test (after Dec 19)", model.score(X_test, y_test))


print(f"training: {len(training)}, validation: {len(validation)}, test: {len(test)}")

joblib.dump(model, "data/model.joblib")
