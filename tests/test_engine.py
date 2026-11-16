from draftiq.models import Hero, Matchup
from draftiq.engine import score_hero

def test_score_hero_adds_counters_and_synergies():
    counters = [Matchup(hero1=1, other=2, score=1, reason="test reason")]
    synergies = [Matchup(hero1=1, other=3, score=1, reason="test reason")]
    counters.append(Matchup(hero1=9, other=2, score=2, reason="other hero"))

    score = score_hero(1, enemies=[2], allies=[3], counters=counters, synergies=synergies)
    assert score == 2