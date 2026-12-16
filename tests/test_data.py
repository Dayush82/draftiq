import json
import pytest
from draftiq.data import load_heroes, load_matchups, load_opendota_matchups, load_stratz_synergies




def test_load_heroes(tmp_path):
    od_path = tmp_path / "od.json"

    od_path.write_text(json.dumps([{"id": 1, "localized_name": "Anti-Mage"}]))

    meta_path = tmp_path / "meta.json"
    meta_path.write_text(json.dumps([{"id": 999, "positions": [1], "aliases": ["am"]}]))

    with pytest.raises(ValueError):
        load_heroes(od_path, meta_path)

def test_name_added_as_aliases(tmp_path):
    od_path = tmp_path / "od.json"
    od_path.write_text(json.dumps([{"id": 1, "localized_name": "Anti-Mage"}]))

    meta_path = tmp_path / "meta.json"
    meta_path.write_text(json.dumps([{"id": 1, "positions": [1], "aliases": ["am"]}]))

    heroes = load_heroes(od_path, meta_path)
    assert "anti-mage" in heroes[1].aliases


def test_load_matchups(tmp_path):
    matchups_path = tmp_path / "matchups.json"
    matchups_path.write_text(json.dumps({
        "counters": [
            {"hero": 1, "vs": 2, "score": 0.5, "reason": "test reason"}
        ],
        "synergies": [
            {"hero": 1, "with": 3, "score": 0.7, "reason": "test reason"}
        ]
    }))
    counters, synergies = load_matchups(matchups_path)
    assert counters[0].other == 2
    assert synergies[1][0].other == 3


def test_load_opendota_matchups(tmp_path):
    opendota_path = tmp_path / "opendota_matchups.json"
    opendota_path.write_text(json.dumps({
        "1": [
            {"hero_id": 2, "advantage": 0.5, "games_played": 100}
        ]
    }))
    matchups = load_opendota_matchups(opendota_path)
    assert matchups[1][0].other == 2
    assert matchups[1][0].score == 0.5
    assert matchups[1][0].games_played == 100


def stratz_hero(rows):
    """Wrap rows the way the STRATZ answer nests them."""
    advantage = [{"with": rows}] if rows else []
    return {"data": {"heroStats": {"heroVsHeroMatchup": {"advantage": advantage}}}}


def test_load_stratz_synergies(tmp_path):
    stratz_path = tmp_path / "stratz_matchups.json"
    stratz_path.write_text(json.dumps({
        "1": stratz_hero([
            {"heroId2": 2, "matchCount": 100, "winCount": 60, "synergy": 3.5}
        ]),
        "5": stratz_hero([]),
    }))
    synergies = load_stratz_synergies(stratz_path)
    assert synergies[1][0].other == 2
    assert synergies[1][0].score == 3.5
    assert synergies[1][0].games_played == 100
    assert 5 not in synergies
