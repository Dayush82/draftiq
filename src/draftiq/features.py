from draftiq.engine import score_team

ROLE_NAMES = ["CARRY", "DISABLER", "DURABLE", "ESCAPE", "INITIATOR", "NUKER", "PUSHER", "SUPPORT"]

def calculate_team_role(team, roles, role_name):
    level = 0
    for hero_id in team:
        level += roles[hero_id].get(role_name, 0)

    return level

def hero_slots(match, roles):
    hero_list = [0] * (max(roles) +1)

    for hero_id in roles:
        if hero_id in match['radiant_team']:
            hero_list[hero_id] +=1
        elif hero_id in match['dire_team']:
            hero_list[hero_id] -=1
    return hero_list

def calculate_counter_difference(radiant_counter, dire_counter):
    return radiant_counter - dire_counter

def calculate_synergy_difference(radiant_synergy, dire_synergy):
    return radiant_synergy - dire_synergy

def calculate_radiant_counter(match, counters):
    radiant_score = score_team(match['radiant_team'], match['dire_team'], counters, {}, 1, 1)
    return radiant_score

def calculate_dire_counter(match, counters):
    dire_score = score_team(match['dire_team'], match['radiant_team'], counters, {}, 1, 1)
    return dire_score

def calculate_radiant_synergy(match, synergies):
    radiant_score = score_team(match['radiant_team'], match['dire_team'], {}, synergies, 1, 1)
    return radiant_score

def calculate_dire_synergy(match, synergies):
    dire_score = score_team(match['dire_team'], match['radiant_team'], {}, synergies, 1, 1)
    return dire_score

def draft_features(match, counters, synergies, roles):
    """Turn one draft into the list of numbers the model reads."""
    radiant_counter = calculate_radiant_counter(match, counters)
    dire_counter = calculate_dire_counter(match, counters)
    radiant_synergy = calculate_radiant_synergy(match, synergies)
    dire_synergy = calculate_dire_synergy(match, synergies)
    hero_slot = hero_slots(match, roles)

    counter_diff = calculate_counter_difference(radiant_counter, dire_counter)
    synergy_diff = calculate_synergy_difference(radiant_synergy, dire_synergy)
    role_diffs = [calculate_team_role(match['radiant_team'], roles, role_name)
                  - calculate_team_role(match['dire_team'], roles, role_name)
                  for role_name in ROLE_NAMES]

    diff = [counter_diff, synergy_diff] + role_diffs + hero_slot
    return diff
