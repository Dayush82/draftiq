import json
import pytest
from draftiq.data import load_heroes, load_matchups, load_opendota_matchups, load_stratz_synergies, load_stratz_counters, load_stratz_roles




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


def stratz_hero(with_rows, vs_rows):
    """Wrap rows the way the STRATZ answer nests them. No rows at all = the empty answer STRATZ sometimes sends."""
    advantage = [{"with": with_rows, "vs": vs_rows}] if with_rows or vs_rows else []
    return {"data": {"heroStats": {"heroVsHeroMatchup": {"advantage": advantage}}}}


def write_stratz_file(tmp_path):
    """Hero 1 has one ally row and one enemy row with different numbers; hero 5 came back empty."""
    stratz_path = tmp_path / "stratz_matchups.json"
    stratz_path.write_text(json.dumps({
        "1": stratz_hero(
            with_rows=[{"heroId2": 2, "matchCount": 100, "winCount": 60, "synergy": 3.5}],
            vs_rows=[{"heroId2": 3, "matchCount": 200, "winCount": 90, "synergy": -1.5}],
        ),
        "5": stratz_hero([], []),
    }))
    return stratz_path


def test_load_stratz_synergies(tmp_path):
    synergies = load_stratz_synergies(write_stratz_file(tmp_path))
    assert synergies[1][0].other == 2
    assert synergies[1][0].score == 3.5
    assert synergies[1][0].games_played == 100
    assert 5 not in synergies


def test_load_stratz_counters(tmp_path):
    counters = load_stratz_counters(write_stratz_file(tmp_path))
    # reads the "vs" rows, not the "with" rows
    assert counters[1][0].other == 3
    assert counters[1][0].score == -1.5
    assert counters[1][0].games_played == 200
    assert 5 not in counters

def test_load_stratz_roles(tmp_path):
    fake = {"data": {"constants": {"heroes": [
        # DISABLER is not the last card (the Bane case)
        {"id": 3, "displayName": "Bane", "roles": [
            {"roleId": "NUKER", "level": 1},
            {"roleId": "DISABLER", "level": 3},
            {"roleId": "SUPPORT", "level": 2}]},
        # no DISABLER card at all
        {"id": 1, "displayName": "Anti-Mage", "roles": [
            {"roleId": "CARRY", "level": 3}]},
    ]}}}
    path = tmp_path / "roles.json"
    path.write_text(json.dumps(fake), encoding="utf-8")

    roles = load_stratz_roles(path)

    assert roles[3] == {"NUKER": 1, "DISABLER": 3, "SUPPORT": 2}
    assert roles[1].get("DISABLER", 0) == 0
