from draftiq.models import Matchup, Recommendation


def score_hero(heroid:int, enemies:list[int], allies:list[int], counters:dict[int, list[Matchup]], synergies:dict[int, list[Matchup]]) -> Recommendation:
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
    reasons = []
    for counter in counters.get(heroid, []):
        if counter.other in enemies:
            score += counter.score
            reasons.append(counter.reason)

    for synergy in synergies.get(heroid, []):
        if synergy.other in allies:
            score += synergy.score
            reasons.append(synergy.reason)

    return Recommendation(heroid, score, reasons)

def top_heroes(candidates: list[int], enemies: list[int], allies: list[int], counters: dict[int, list[Matchup]], synergies: dict[int, list[Matchup]], n: int = 3) -> list[Recommendation]:
    recs = [score_hero(hero, enemies, allies, counters, synergies) for hero in candidates if hero not in enemies and hero not in allies]
    return sorted(recs, key=lambda rec: rec.score, reverse=True)[:n]