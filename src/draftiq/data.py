import json
from draftiq.models import Hero, Matchup




def load_matchups(path="data/matchups.json") -> tuple[list[Matchup], dict[int, list[Matchup]]]:    
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    counters = []
    synergies = {}

    for item  in data["counters"]:
        m = Matchup(hero1=item["hero"], other= item["vs"], score=item["score"], games_played = item.get("games_played", 0))
        counters.append(m)

    for item in data["synergies"]:
        m = Matchup(hero1=item["hero"], other=item["with"], score=item["score"], games_played = item.get("games_played", 0))
        if item["hero"] not in synergies:
            synergies[item["hero"]] = []
        synergies[item["hero"]].append(m)

    return counters, synergies
def load_opendota_matchups(path="data/opendota_matchups.json") -> dict[int, list[Matchup]]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    data_matchups: dict[int, list[Matchup]] = {}
    for hero_id, matchups in data.items():
        data_matchups[int(hero_id)] = [Matchup(hero1=int(hero_id), other=m["hero_id"], score=float(m["advantage"]), games_played=int(m["games_played"])) for m in matchups]
    return data_matchups

def load_heroes(opendota_path = "data/opendota_heroes.json",
    metas_path = "data/hero_meta.json")-> dict[int, Hero]:
    with open(opendota_path, "r", encoding="utf-8") as f:
        heroes_data = json.load(f)  

    with open(metas_path, "r", encoding="utf-8") as f:
        metas = json.load(f)

    open_dota_hero_ids = {hero["id"] for hero in heroes_data}
    
    for meta in metas:
        if meta["id"] not in open_dota_hero_ids:
            raise ValueError(f"Meta data contains hero ID {meta['id']} which is not present in OpenDota heroes data.")


    result: dict[int, Hero] = {}
    
    metas_by_id = {meta["id"]: meta for meta in metas}

    for hero in heroes_data:
        hero_id = hero["id"]
        name = hero["localized_name"]
        meta = metas_by_id.get(hero_id, {})
        positions = meta.get("positions", [])
        aliases = meta.get("aliases", [])+[name.lower()]
     
        result[hero_id] = Hero(id=hero_id, name=name, positions=positions, aliases=aliases)
    return result
def load_stratz_synergies(stratz_path = "data/stratz_matchups.json") -> dict[int, list[Matchup]]:
    with open(stratz_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    data_matchups: dict[int, list[Matchup]] = {}
    
    for hero_id, matchups in data.items():
        advantage = matchups["data"]["heroStats"]["heroVsHeroMatchup"]["advantage"]
        if not advantage:
            continue
        
        data_matchups[int (hero_id)] = [Matchup(hero1=int(hero_id), other=int(m["heroId2"]), score=float(m["synergy"]), games_played=int(m.get("matchCount", 0)), win_count=int(m["winCount"])) for m in advantage[0]["with"]]
    return data_matchups

def load_stratz_counters(stratz_path = "data/stratz_matchups.json") -> dict[int, list[Matchup]]:
    with open(stratz_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    data_matchups: dict[int, list[Matchup]] = {}
    
    for hero_id, matchups in data.items():
        advantage = matchups["data"]["heroStats"]["heroVsHeroMatchup"]["advantage"]
        if not advantage:
            continue

        data_matchups[int (hero_id)] = [Matchup(hero1=int(hero_id), other=int(m["heroId2"]), score=float(m["synergy"]), games_played=int(m.get("matchCount", 0)), win_count=int(m["winCount"])) for m in advantage[0]["vs"]]
    return data_matchups

def load_stratz_roles(stratz_path: str = "data/stratz_roles.json") -> dict[int, dict[str, int]]:
    with open(stratz_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    data_hero: dict[int, dict[str, int]] = {}

    heroes = data["data"]["constants"]["heroes"]

    for hero in heroes:
        data_roles: dict[str, int] = {}
        for roles in hero["roles"]:
            data_roles[roles["roleId"]] = roles["level"]
        
        data_hero[hero["id"]] = data_roles
    return data_hero
