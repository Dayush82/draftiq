from draftiq.models import Matchup


def score_hero(heroid:int, enemies:list[int], allies:list[int], counters:list[Matchup], synergies:list[Matchup]) -> int:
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
    for counter in counters:
        if heroid == counter.hero1:
            if counter.other in enemies:
                score += counter.score

    for synergy in synergies:
        if heroid == synergy.hero1:
            if synergy.other in allies:
                score += synergy.score

    return score

def top_heroes(candidates: list[int], enemies: list[int], allies: list[int], counters: list[Matchup], synergies: list[Matchup], n: int = 3) -> list[int]:
    hero_scores = [(hero, score_hero(hero, enemies, allies, counters, synergies)) for hero in candidates if hero not in enemies and hero not in allies]
    return [hero for hero, score in sorted(hero_scores, key=lambda x: x[1], reverse=True)[:n]]