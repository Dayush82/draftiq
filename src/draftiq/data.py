import json
from draftiq.models import Hero, Matchup




def load_matchups(path="data/matchups.json") -> tuple[list[Matchup], list[Matchup]]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    counters = []
    synergies = []

    for item  in data["counters"]:
        m = Matchup(hero1=item["hero"], other= item["vs"], score=item["score"], reason=item["reason"])
        counters.append(m)

    for item in data["synergies"]:
        m = Matchup(hero1=item["hero"], other=item["with"], score=item["score"], reason=item["reason"])
        synergies.append(m)

    return counters, synergies

def load_heroes(opendota_path = "data/opendota_heroes.json",
    metas_path = "data/hero_meta.json")-> dict[int, Hero]:
    with open(opendota_path, "r", encoding="utf-8") as f:
        heroes_data = json.load(f)

    with open(metas_path, "r", encoding="utf-8") as f:
        metas = json.load(f)

    names = {hero["id"]: hero["localized_name"] for hero in heroes_data}

    result: dict[int, Hero] = {}
    for meta in metas:
        hero_id = meta["id"]
        if hero_id in names:
            name = names[hero_id]
            hero = Hero(
                id=hero_id,
                name=name,
                positions=meta["positions"],
                aliases=meta["aliases"] + [name.lower()]
            )
            result[hero_id] = hero
        else:
            raise ValueError(f"Hero ID {hero_id} in meta.json not found in opendota_heroes.json")
    return result