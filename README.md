# DraftIQ

A Dota 2 draft assistant for mid players. It reads the draft from a screenshot, tries each free mid
hero on your team, and recommends the three with the highest predicted win chance.

Research question: can a data-driven recommender beat simple win-rate rankings?

## Results

A logistic regression model predicts the winner from the draft alone (patch 7.42, ranked All Pick).

| Model | Accuracy |
|---|---|
| Always guess Radiant | 50.9% |
| Hand-made score (counters + synergies) | 54.78% |
| AI: counters, synergies, hero roles, individual heroes | **57.81%** |

The 57.81% is measured on 74,084 matches played after the STRATZ data was downloaded, so the
counter and synergy numbers cannot contain those results (no leakage). The model was trained on
138,350 matches from Dec 9 to Dec 19, 2026.

The draft explains only part of who wins, since most of it depends on how the game is played.
Published draft-only models report around 63-77%, mostly on older patches, lower skill levels or
random (not time-based) splits.

## How it works

1. **Read the draft:** take a screenshot during strategy time. Each of the 10 hero boxes is cut out
   and compared with hero portraits. Empty and hovered slots are ignored, only locked heroes count.
2. **Describe the draft as numbers:**
   - counter difference (how well each team's heroes do against the enemy heroes, from STRATZ)
   - synergy difference (how well each team's heroes do together, from STRATZ)
   - role differences (carry, disabler, support, ... levels added up per team)
   - one slot per hero (+1 Radiant, -1 Dire), so the model learns each hero's own strength this patch
3. **Predict:** logistic regression gives the chance that Radiant wins.

4. **Recommend:** put each free mid hero in your team's empty slot, ask the model for your side's win
   chance, and show the best three.

Example output:

```
Top Heroes:
Tinker: 61%
Void Spirit: 58%
Puck: 57%
```

## Limitations

- Only the 10 mid heroes in `data/hero_meta.json` can be recommended.
- The screenshot must be a full 1920x1200 Dota screen, because the hero boxes are cut out at fixed
  positions. Other sizes can crash the app.
- The model was trained on full 5v5 drafts. With picks still missing, use the percentages to compare
  heroes rather than as exact win chances.
- The app does not show the reasons behind a recommendation yet.

## Setup

Python 3.12. With conda:

```
conda create -n dota2 python=3.12
conda activate dota2
pip install -e ".[dev]"
```

For STRATZ data, put your API token in a `.env` file in the repo root:

```
STRATZ_TOKEN=your-token
```

## Usage

Run everything from the repo root.

Download data:

```
python scripts/fetch_opendota.py heroes
python scripts/fetch_opendota.py patch      # training matches, Dec 9-19
python scripts/fetch_opendota.py new        # test matches, after Dec 19
python scripts/fetch_stratz.py matchups
python scripts/fetch_stratz.py roles
```

Train and test the model (also saves it to `data/model.joblib`, which is already in the repo):

```
python scripts/train.py
```

Get a recommendation from the newest screenshot in `~/Pictures/Screenshots` (the app asks if you are
Radiant or Dire):

```
python -m draftiq.cli
```

Run the tests:

```
pytest
```

## Project layout

- `src/draftiq/`: data loading, scoring engine, model features, predictions and CLI
- `scripts/`: data downloads, hero recognition, evaluation and training (network code stays here)
- `tests/`: pytest tests with small fake data files
- `data/`: downloaded and hand-made data and the trained model (the large match files are not in git)

## Data and fair play

Match data comes from [OpenDota](https://www.opendota.com) and hero matchups and roles from
[STRATZ](https://stratz.com). DraftIQ only reads screenshots. It does not read game memory, modify
the game or automate any input.
