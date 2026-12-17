from pathlib import Path

import cv2
from draftiq.data import load_heroes


LOCKED_MIN_STD = 45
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

def load_hero_icon(image_path):
    # Load the hero icon image
    hero_icon = cv2.imread(image_path)
    return hero_icon

def load_heroes_icons():
    heroes = load_heroes()
    # Load the hero icon image
    hero_icons = {}
    for hero in heroes.keys():
        hero_icon_path = f"data/hero_icons/{hero}.png"
        hero_icon = load_hero_icon(hero_icon_path)
        hero_icons[hero] = hero_icon
    return hero_icons


def is_locked(hero_box):

    # Calculate the standard deviation of pixel intensities
    std_dev = hero_box.std()

    # If the standard deviation is below a certain threshold, consider it locked
    return std_dev > LOCKED_MIN_STD

def identify_hero(hero_box, hero_icons):
    best_match = None
    best_score = None  # Initialize with a large value for comparison

    if is_locked(hero_box):
        for hero_id, hero_icon in hero_icons.items():
            # Resize the hero icon to match the size of the cropped hero box
            resized_hero_icon = cv2.resize(hero_icon, (hero_box.shape[1], hero_box.shape[0]))
            # Compute the absolute difference between the cropped hero box and the resized hero icon
            diff = cv2.absdiff(hero_box, resized_hero_icon)
            score = sum(cv2.sumElems(diff))  # Sum of absolute differences
            if best_score is None or score < best_score:
                best_score = score
                best_match = hero_id
    else:
        return None  # Return None if the hero is not locked
        
    
    return best_match

def picked_heroes(image_path):
    hero_boxes = crop_hero_icons(str(image_path))
    hero_icons = load_heroes_icons()
    picked_hero_ids = []
    for hero_box in hero_boxes:
        hero_id = identify_hero(hero_box, hero_icons)
        picked_hero_ids.append(hero_id)
    return picked_hero_ids

