import pytest
from draftiq.cli import find_heroes
from draftiq.models import Hero


def test_find_heroes():
    test_heroes = {
        1: Hero(id=1, name="Hero1", aliases=["hero1", "h1"], positions=[1]),
        2: Hero(id=2, name="Hero2", aliases=["hero2", "h2"], positions=[2]),
        3: Hero(id=3, name="Hero3", aliases=["hero3", "h3"], positions=[3]),
        4: Hero(id=4, name="EarthShaker", aliases=["es"], positions=[4])
    }
    result = find_heroes("hero1", test_heroes)
    assert result == [1]
    assert find_heroes("es", test_heroes) == [4]