from draftiq.features import draft_features

def win_chance(model, match, counters, synergies, roles, side):
    diff = draft_features(match, counters, synergies, roles)
    predict = model.predict_proba([diff])
    if side == "r":
        return predict[0][1]
    else:
        return predict[0][0]


def rank_heroes(candidates, allied_ids, enemy_ids, model, counters, synergies, roles, side):
    """Try each free hero on your team and sort them by win chance (best first)."""
    results = []
    for hero_id in candidates:
        if hero_id in enemy_ids or hero_id in allied_ids:
            continue

        if side == "r":
            match = {
                "radiant_team": allied_ids + [hero_id],
                "dire_team": enemy_ids,
            }
        else:
            match = {
                "radiant_team": enemy_ids,
                "dire_team": allied_ids + [hero_id],
            }

        predict = win_chance(model, match, counters, synergies, roles, side)
        results.append((predict, hero_id))
    return sorted(results, reverse=True)
