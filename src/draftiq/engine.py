from draftiq.models import Matchup, Recommendation


def score_hero(heroid:int, enemies:list[int], allies:list[int], counters:list[Matchup], synergies:list[Matchup]) -> Recommendation:
    """
    Score a hero based on the enemies and allies present in the game.

    :param heroid: The ID of the hero to score.
    :param enemies: A list of enemy hero IDs.
    :param allies: A list of ally hero IDs.
    :param counters: A list of hero IDs that counter the given hero.
    :param synergies: A list of hero IDs that synergize with the given hero.
    :return: A float score representing the effectiveness of the hero in the current game context.
    """
    score = 0
    reasons = []
    for counter in counters:
        if heroid == counter.hero1:
            if counter.other in enemies:
                score += counter.score
                reasons.append(counter.reason)

    for synergy in synergies:
        if heroid == synergy.hero1:
            if synergy.other in allies:
                score += synergy.score
                reasons.append(synergy.reason)

    return Recommendation(heroid, score, reasons)

def top_heroes(candidates: list[int], enemies: list[int], allies: list[int], counters: list[Matchup], synergies: list[Matchup], n: int = 3) -> list[Recommendation]:
    recs = [score_hero(hero, enemies, allies, counters, synergies) for hero in candidates if hero not in enemies and hero not in allies]
    return sorted(recs, key=lambda rec: rec.score, reverse=True)[:n]