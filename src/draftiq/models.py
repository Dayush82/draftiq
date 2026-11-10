from dataclasses import dataclass


@dataclass
class Hero:
    id: int
    name: str
    positions: list[int]
    aliases: list[str]
    