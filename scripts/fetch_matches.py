import requests

data_url = "https://api.opendota.com/api/explorer"

query = """
    SELECT match_id, radiant_team, dire_team, radiant_win, avg_rank_tier
    FROM public_matches
    WHERE avg_rank_tier is not null
    AND match_id IS NOT NULL
    AND radiant_team IS NOT NULL
    AND dire_team IS NOT NULL
    AND radiant_win IS NOT NULL
    AND match_id BETWEEN 9153900000 AND 9154000000
    AND lobby_type = 7
    AND game_mode = 22
    LIMIT 10
"""
