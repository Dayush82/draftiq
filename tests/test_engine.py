from draftiq.models import Hero, Matchup, Recommendation
from draftiq.engine import score_hero, top_heroes

def test_score_hero_adds_counters_and_synergies():
    counters = {1: [Matchup(hero1=1, other=2, score=1, reason="test reason", games_played=100)]}
    synergies = {1: [Matchup(hero1=1, other=3, score=1, reason="test reason", games_played=100)]}
    counters[9] = [Matchup(hero1=9, other=2, score=2, reason="other hero", games_played=100)]

    rec = score_hero(1, enemies=[2], allies=[3], counters=counters, synergies=synergies)
    assert rec.reasons == ["test reason", "test reason"]
    assert rec.score ==2

def test_top_heroes_ranks_and_skips_picked():
    # hero 1 scores 2, hero 4 scores 1, hero 5 scores 3 BUT is already an ally
    counters = {
        1: [Matchup(hero1=1, other=2, score=2, reason="x", games_played=100)],
        4: [Matchup(hero1=4, other=2, score=1, reason="x", games_played=100)]
    }
    synergies = {5: [Matchup(hero1=5, other=3, score=3, reason="x", games_played=100)]}

    result = top_heroes(candidates=[1, 4, 5], enemies=[2], allies=[3, 5],
                        counters=counters, synergies=synergies, n=2)

    assert result == [Recommendation(hero=1, score=2, reasons=['x']), Recommendation(hero=4, score=1, reasons=['x'])]
