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
    reason: str


@dataclass
class Recommendation:
    hero: int
    score:float
    reasons:list[str]