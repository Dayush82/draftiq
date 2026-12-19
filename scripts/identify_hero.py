from pathlib import Path

import cv2
import numpy as np


LOCKED_MIN_STD = 45
PATTERN_MIN_SCORE = 0.8  # picked heroes score 0.88+, empty slots about 0.70
PICKED_MIN_CONTRAST = 0.65  # picked 0.96+, hovered about 0.33
PORTRAIT_DIR = Path("data/hero_portraits")
SCREENSHOT_DIR = Path.home() / "Pictures" / "Screenshots"


def newest_screenshot(folder: Path = SCREENSHOT_DIR) -> Path:
    """The most recently changed .png in the folder (your last screenshot)."""
    screenshots = list(folder.glob("*.png"))
    if not screenshots:
        raise FileNotFoundError(f"No .png screenshots in {folder}")
    return max(screenshots, key=lambda path: path.stat().st_mtime)


def crop_hero_icons(image_path):
    # Load the image
    image = cv2.imread(image_path)
    hero_boxes = []
    for hero in (100, 1145):
        for slot in range(5):
            x_start = hero + (slot * 138)
            x_end = x_start + 125
            hero_box = image[0:80, x_start:x_end]
            hero_boxes.append(hero_box)
    return hero_boxes

def load_portraits(folder: Path = PORTRAIT_DIR) -> list[tuple[int, np.ndarray]]:
    """(hero id, portrait) pairs. A hero with arcanas has several: 14.png, 14_alt1.png, ..."""
    return [(int(path.stem.split("_")[0]), cv2.imread(str(path))) for path in sorted(folder.glob("*.png"))]


def is_locked(hero_box):

    # Calculate the standard deviation of pixel intensities
    std_dev = hero_box.std()

    # If the standard deviation is below a certain threshold, consider it locked
    return std_dev > LOCKED_MIN_STD

def match_portrait(hero_box, portrait) -> tuple[float, float]:
    """Compare a slot with a portrait: (pattern score, contrast).

    Pattern ignores brightness, 1.0 = perfect. Contrast is the slot's compared with the portrait's own:
    about 1.0 when picked, about 0.3 when only hovered (faded).
    """
    small = cv2.resize(portrait, (132, 74), interpolation=cv2.INTER_AREA)  # portrait size in the top bar
    middle = hero_box[15:65, 25:100]  # skip the slanted edges
    _, score, _, (x, y) = cv2.minMaxLoc(cv2.matchTemplate(small, middle, cv2.TM_CCOEFF_NORMED))
    matched_part = small[y:y + middle.shape[0], x:x + middle.shape[1]]
    return score, float(middle.std() / max(matched_part.std(), 1))


def identify_hero(hero_box, portraits) -> int | None:
    """The picked hero's id, or None for an empty or hovered slot."""
    matches = [(*match_portrait(hero_box, portrait), hero_id) for hero_id, portrait in portraits]
    score, contrast, hero_id = max(matches)
    if score > PATTERN_MIN_SCORE:
        return hero_id if contrast > PICKED_MIN_CONTRAST else None
    # No clear match but the slot is bright: probably a skin we have no portrait of, so take the best guess.
    return hero_id if is_locked(hero_box) else None


def picked_heroes(image_path):
    hero_boxes = crop_hero_icons(str(image_path))
    portraits = load_portraits()
    picked_hero_ids = []
    for hero_box in hero_boxes:
        hero_id = identify_hero(hero_box, portraits)
        picked_hero_ids.append(hero_id)
    return picked_hero_ids

