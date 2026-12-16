from draftiq.models import Hero, Recommendation
from draftiq.data import load_heroes, load_matchups, load_opendota_matchups, load_stratz_synergies, load_stratz_counters
from draftiq.engine import top_heroes
import difflib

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
        reasons = recommendation.reasons
        print(f"{name} (score {score})")
        for reason in reasons:
            print(f"  - {reason}")

def main():
    hero_pool = []
    heroes = load_heroes()
    synergies = load_stratz_synergies()
    counters = load_stratz_counters()
    enemies = input("Enter enemy heroes (comma-separated): ")
    enemy_ids = read_heroes(enemies, heroes, hero_pool)
    allied_heroes = input("Enter allied heroes (comma-separated): ")
    allied_ids = read_heroes(allied_heroes, heroes, hero_pool)

    print("Enemy heroes:", [id_to_name(hero_id, heroes) for hero_id in enemy_ids])
    print("Allied heroes:", [id_to_name(hero_id, heroes) for hero_id in allied_ids])
    candidates = [hero.id for hero in heroes.values() if 2 in hero.positions]  
    recommendations = top_heroes(candidates, enemy_ids, allied_ids, counters, synergies)

    print_rec_heroes(recommendations, heroes)


   
    
if __name__ == "__main__":
    main()