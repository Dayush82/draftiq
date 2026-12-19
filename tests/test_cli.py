import pytest
from draftiq.cli import find_heroes, read_heroes, print_rec_heroes
from draftiq.models import Hero, Matchup, Recommendation


test_heroes = {
        1: Hero(id=1, name="Hero1", aliases=["hero1", "h1"], positions=[1]),
        2: Hero(id=2, name="Hero2", aliases=["hero2", "h2"], positions=[2]),
        3: Hero(id=3, name="Hero3", aliases=["hero3", "h3"], positions=[3]),
        4: Hero(id=4, name="EarthShaker", aliases=["es"], positions=[4])
    }

def test_find_heroes():
    
    result = find_heroes("hero1", test_heroes)
    assert result == [1]
    assert find_heroes("es", test_heroes) == [4]

def test_read_heroes_duplicate(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "h2")
    hero_pool = []
    result = read_heroes("h1, h1", test_heroes, hero_pool)

    assert result == [1, 2]

def test_read_heroes_skip(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _:"skip")
    hero_pool = []
    result = read_heroes("h1, something", test_heroes, hero_pool)
    assert result == [1]


def test_read_heroes_skip_taken(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "skip")   # was "h2"
    hero_pool = []
    result = read_heroes("h1, h1", test_heroes, hero_pool)

    assert result == [1]   # was [1, 2]

def test_read_heroes_skip_messy(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: " Skip ")
    hero_pool = []
    result = read_heroes("h1, something", test_heroes, hero_pool)
    assert result == [1]


def test_print_rec_heroes(capsys):
    rec = [Recommendation(
        hero=2,
        score=2.1,
        counter=[Matchup(hero1=2, other=1, score=3.2, games_played=100)],
        synergies=[Matchup(hero1=2, other=4, score=-1.1, games_played=100)],
    )]
    print_rec_heroes(rec, test_heroes)
    result = capsys.readouterr().out

    assert result == "Top Heroes:\nHero2 (score 2.10)\n  - 3.20% vs Hero1\n  - -1.10% with EarthShaker\n"

def test_read_heroes_did_you_mean(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "y")
    hero_pool = []
    result = read_heroes("h1, esk", test_heroes, hero_pool)
    assert result == [1, 4]