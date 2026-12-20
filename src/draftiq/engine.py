from draftiq.models import Matchup, Recommendation


def score_hero(heroid:int, enemies:list[int], allies:list[int], counters:dict[int, list[Matchup]], synergies:dict[int, list[Matchup]], synergy_weight: float = 1, counter_weight: float = 1) -> Recommendation:
    """
    Score a hero based on the enemies and allies present in the game.

    :param heroid: The ID of the hero to score.
    :param enemies: A list of enemy hero IDs.
    :param allies: A list of ally hero IDs.
    :param counters: A dictionary mapping hero IDs to lists of matchups where they counter each other.
    :param synergies: A dictionary mapping hero IDs to lists of matchups where they synergize with each other.
    :return: A float score representing the effectiveness of the hero in the current game context.
    """
    score = 0
    counters_list = []
    synergies_list = []
    for counter in counters.get(heroid, []):
        if counter.other in enemies:
            score += counter.score * counter_weight
            counters_list.append(counter)

    for synergy in synergies.get(heroid, []):
        if synergy.other in allies:
            score += synergy.score * synergy_weight
            synergies_list.append(synergy)

    return Recommendation(heroid, score, counters_list, synergies_list)

def score_team(team: list[int], enemies: list[int], counters: dict[int, list[Matchup]], synergies: dict[int, list[Matchup]], synergy_weight: float = 1, counter_weight: float = 1) -> float:
    """Add up the scores of all heroes in the team (higher = better draft)."""
    total = 0
    for hero in team:
        # The whole team can be passed as allies: a hero has no synergy row with itself.
        total += score_hero(hero, enemies, team, counters, synergies, synergy_weight, counter_weight).score
    return total

def top_heroes(candidates: list[int], enemies: list[int], allies: list[int], counters: dict[int, list[Matchup]], synergies: dict[int, list[Matchup]], n: int = 3, synergy_weight: float = 1, counter_weight: float = 1) -> list[Recommendation]:
    recs = [score_hero(hero, enemies, allies, counters, synergies, synergy_weight, counter_weight) for hero in candidates if hero not in enemies and hero not in allies]
    return sorted(recs, key=lambda rec: rec.score, reverse=True)[:n]

def shrunk_score(matchup: Matchup, trust_games: int =50  , typical_score: float=36.0) -> float:

    w = matchup.games_played /(matchup.games_played + trust_games)
    adjusted_score  = w * matchup.score + (1 - w) * typical_score

    return adjusted_score