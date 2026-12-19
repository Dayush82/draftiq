from draftiq.models import Hero, Matchup, Recommendation
from draftiq.engine import score_hero, score_team, top_heroes, shrunk_score

def test_score_hero_adds_counters_and_synergies():
    counters = {1: [Matchup(hero1=1, other=2, score=1, games_played=100)]}
    synergies = {1: [Matchup(hero1=1, other=3, score=1, games_played=100)]}
    counters[9] = [Matchup(hero1=9, other=2, score=2, games_played=100)]

    rec = score_hero(1, enemies=[2], allies=[3], counters=counters, synergies=synergies)
    assert rec.counter == [Matchup(hero1=1, other=2, score=1, games_played=100)]
    assert rec.synergies == [Matchup(hero1=1, other=3, score=1, games_played=100)]
    assert rec.score ==2

def test_top_heroes_ranks_and_skips_picked():
    # hero 1 scores 2, hero 4 scores 1, hero 5 scores 3 BUT is already an ally
    counters = {
        1: [Matchup(hero1=1, other=2, score=2, games_played=100)],
        4: [Matchup(hero1=4, other=2, score=1, games_played=100)]
    }
    synergies = {5: [Matchup(hero1=5, other=3, score=3, games_played=100)]}

    result = top_heroes(candidates=[1, 4, 5], enemies=[2], allies=[3, 5],
                        counters=counters, synergies=synergies, n=2)

    assert result == [
        Recommendation(hero=1, score=2, counter=counters[1], synergies=[]),
        Recommendation(hero=4, score=1, counter=counters[4], synergies=[]),
    ]

def test_shrunk_score():
    matchup = Matchup(hero1=1, other=2, score=50, games_played=10)
    adjusted_score = shrunk_score(matchup, trust_games=50, typical_score=36.0)
    expected_score = (10 / (10 + 50)) * 50 + (50 / (10 + 50)) * 36.0
    assert abs(adjusted_score - expected_score) < 1e-6


def test_score_team_adds_up_all_heroes():
    counters = {
        1: [Matchup(hero1=1, other=3, score=2, games_played=100)],
        2: [Matchup(hero1=2, other=3, score=-0.5, games_played=100)],
    }
    synergies = {
        1: [Matchup(hero1=1, other=2, score=1, games_played=100)],
        2: [Matchup(hero1=2, other=1, score=1, games_played=100)],
    }

    assert score_team([1, 2], enemies=[3], counters=counters, synergies=synergies) == 3.5
