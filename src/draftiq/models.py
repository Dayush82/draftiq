from dataclasses import dataclass

@dataclass
class Hero:
    id: int
    name: str
    positions: list[int]
    aliases: list[str]

@dataclass
class Matchup:
    hero1: int
    other: int
    score: float
    games_played: int
    win_count: int = 0


@dataclass
class Recommendation:
    hero: int
    score:float
    counter: list[Matchup]
    synergies: list[Matchup]