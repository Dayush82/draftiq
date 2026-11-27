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
    score: int
    reason: str


@dataclass
class Recommendation:
    hero: int
    score:int
    reasons:list[str]