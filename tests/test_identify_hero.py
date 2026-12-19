import cv2
import numpy as np

from scripts.identify_hero import identify_hero, is_locked


def fake_icon(seed: int) -> np.ndarray:
    """A blotchy 256x144 picture, different for every seed."""
    small = np.random.default_rng(seed).integers(0, 256, (9, 16, 3), dtype=np.uint8)
    return cv2.resize(small, (256, 144), interpolation=cv2.INTER_CUBIC)


PORTRAITS = [(1, fake_icon(1)), (2, fake_icon(2)), (2, fake_icon(3))]  # hero 2 also has an arcana


def slot_showing(portrait: np.ndarray) -> np.ndarray:
    """The portrait as the top bar shows it: 132x74, cropped to the 125x80 slot."""
    small = cv2.resize(portrait, (132, 74), interpolation=cv2.INTER_AREA)
    slot = np.zeros((80, 125, 3), dtype=np.uint8)
    slot[6:80] = small[:, 3:128]
    return slot


def test_identify_hero_finds_dark_hero():
    dark = fake_icon(4) // 4
    slot = slot_showing(dark)
    assert not is_locked(slot)  # the brightness check alone would call this empty
    assert identify_hero(slot, PORTRAITS + [(4, dark)]) == 4


def test_identify_hero_finds_arcana():
    assert identify_hero(slot_showing(fake_icon(3)), PORTRAITS) == 2


def test_identify_hero_ignores_hovered_hero():
    faded = slot_showing(fake_icon(1)) // 3 + 30
    assert identify_hero(faded, PORTRAITS) is None


def test_identify_hero_empty_slot_is_none():
    gradient = np.linspace(40, 80, 80, dtype=np.uint8)
    slot = np.repeat(np.repeat(gradient[:, None, None], 125, axis=1), 3, axis=2)
    assert identify_hero(slot, PORTRAITS) is None
