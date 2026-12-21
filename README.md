# DraftIQ

A Dota 2 draft assistant. It reads the draft from a screenshot, then recommends a hero for your
position based on counters against the enemy picks, synergy with your allies and the current patch,
and explains why.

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

The CLI recommendations still use the hand-made score. Using the trained model for recommendations
is the next step.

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

Train and test the model:

```
python scripts/train.py
```

Get a recommendation from your newest screenshot:

```
python -m draftiq.cli
```

Run the tests:

```
pytest
```

## Project layout

- `src/draftiq/`: data loading, scoring engine and CLI
- `scripts/`: data downloads, hero recognition, evaluation and training (network code stays here)
- `tests/`: pytest tests with small fake data files
- `data/`: downloaded and hand-made data (the large match files are not in git)

## Data and fair play

Match data comes from [OpenDota](https://www.opendota.com) and hero matchups and roles from
[STRATZ](https://stratz.com). DraftIQ only reads screenshots. It does not read game memory, modify
the game or automate any input.
