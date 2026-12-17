import cv2
from draftiq.data import load_heroes

def crop_hero_icon(image_path):
    # Load the image
    image = cv2.imread(image_path)
    hero_box = image[0:80, 100:225]
    hero_icon = cv2.imwrite("data/screenshot/hero_icon.png", hero_box)  # Crop the hero icon area and save it as a separate image)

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

def identify_hero(hero_box, hero_icons):
    best_match = None
    best_score = None  # Initialize with a large value for comparison

    for hero_id, hero_icon in hero_icons.items():
        # Resize the hero icon to match the size of the cropped hero box
        resized_hero_icon = cv2.resize(hero_icon, (hero_box.shape[1], hero_box.shape[0]))

        # Compute the absolute difference between the cropped hero box and the resized hero icon
        diff = cv2.absdiff(hero_box, resized_hero_icon)
        score = sum(cv2.sumElems(diff))  # Sum of absolute differences

        if best_score is None or score < best_score:
            best_score = score
            best_match = hero_id
    
    return best_match

crop_hero_icon("data/screenshot/example.png")  # Replace with the actual path to your image
hero_id = identify_hero(load_hero_icon("data/screenshot/hero_icon.png"), load_heroes_icons())
print(f"Identified Hero: {hero_id}")