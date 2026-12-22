from draftiq.models import Hero, Recommendation
from draftiq.data import load_heroes, load_stratz_counters, load_stratz_roles, load_stratz_synergies
from draftiq.predict import rank_heroes
from scripts.identify_hero import newest_screenshot, picked_heroes
import difflib
import joblib

SKIP_WORD = "skip"
def find_heroes(text: str, heroes: dict[int, Hero]) -> list[int]:


    return [hero.id for hero in heroes.values() if text.lower() in hero.aliases]
def read_heroes(prompt: str, heroes: dict[int, Hero], hero_pool: list[int]) -> list[int]:

    hero_ids = []

    for user_text in prompt.split(","):
        if not user_text.strip():
            continue
        found = find_heroes(user_text.strip(), heroes)
        while not found or any(hero_id in hero_pool for hero_id in found):
            if not found:
                did_you_mean = difflib.get_close_matches(user_text, [alias for hero in heroes.values() for alias in hero.aliases ])
                if did_you_mean == []:
                    user_text = input(f"Unknown hero, please input again or type {SKIP_WORD} for skip: ").strip().lower()
                else:
                    user_text = input(f"Did you mean {did_you_mean}?. if its yes type enter y if not enter n").strip().lower()
                    if user_text == "y":
                        found = find_heroes(did_you_mean[0], heroes)
                
            else:
                user_text = input(f"Hero is already taken, please input again or type {SKIP_WORD} for skip: ").strip().lower()
            if user_text == SKIP_WORD or user_text == "n":
                found = []
                break
            elif user_text !="y":
                found = find_heroes(user_text.strip(), heroes)

       
        hero_ids.extend(found)
        hero_pool.extend(found)
        
                    
    
    return hero_ids

def id_to_name(hero_id: int, heroes: dict[int, Hero]) -> str:
    hero = heroes.get(hero_id)
    return hero.name if hero else "Unknown Hero"
def print_rec_heroes(recommendations: list[Recommendation], heroes: dict[int, Hero]) -> None:
    print("Top Heroes:")
    for recommendation in recommendations:
        name = id_to_name(recommendation.hero, heroes)
        score = recommendation.score
        print(f"{name} (score {score:.2f})")
        for counter in recommendation.counter:
            print(f"  - {counter.score:.2f}% vs {id_to_name(counter.other, heroes)}")
        for synergy in recommendation.synergies:
            print(f"  - {synergy.score:.2f}% with {id_to_name(synergy.other, heroes)}")

def filter_nones(hero_ids: list[int | None]) -> list[int]:
    picked_ids = []
    for hero_id in hero_ids:
        if hero_id is not None:
            picked_ids.append(hero_id)
    return picked_ids


def main():
    hero_pool = []
    heroes = load_heroes()
    synergies = load_stratz_synergies()
    counters = load_stratz_counters()
    roles = load_stratz_roles()
    model = joblib.load("data/model.joblib")
    while True:
        which_side = input("Are you on the Radiant or Dire side? (R/D): ").strip().lower()
        if which_side in ["r", "d"]:
            break
        else:
            print("Invalid input. Please enter 'R' for Radiant or 'D' for Dire.")
    
    screenshot = newest_screenshot()
    print(f"Reading screenshot: {screenshot.name}")
    identified_heroes = picked_heroes(screenshot)

    if which_side == "r":
        enemy_ids = identified_heroes[5:]
        allied_ids = identified_heroes[:5]
    elif which_side == "d":
        enemy_ids = identified_heroes[:5]
        allied_ids = identified_heroes[5:]
    
    enemy_ids = filter_nones(enemy_ids)
    allied_ids = filter_nones(allied_ids)

    print("Enemy heroes:", [id_to_name(hero_id, heroes) for hero_id in enemy_ids])
    print("Allied heroes:", [id_to_name(hero_id, heroes) for hero_id in allied_ids])
    candidates = [hero.id for hero in heroes.values() if 2 in hero.positions]  
    recommendations = rank_heroes(candidates, allied_ids, enemy_ids, model, counters, synergies, roles, which_side)[:3]

    print("Top Heroes:")
    for chance, hero_id in recommendations:
        print(f"{id_to_name(hero_id, heroes)}: {chance:.0%}")


   
    
if __name__ == "__main__":
    main()