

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