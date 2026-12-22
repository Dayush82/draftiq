import json
from draftiq.features import ROLE_NAMES, draft_features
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


def load_counters_synergies():
    synergies = load_stratz_synergies()
    counters = load_stratz_counters()
    return counters, synergies

def build_data(matches, roles):
    

    X = []
    y = []
    for match in matches:
        diff = draft_features(match, counters, synergies, roles)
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
