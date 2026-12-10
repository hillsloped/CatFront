LEVELS = {
    1: {
        "name": "1-1",
        "lanes": 2,
        "player_tower_hp": 100,
        "enemy_tower_hp": 35,
        "enemy": "uncat",
        "spawn_min": 9,
        "spawn_max": 14,
        "enemy_limit": 1,
        "tutorial": True,
        "rewards": ["shieldcat"],
    },
    2: {
        "name": "1-2",
        "lanes": 1,
        "player_tower_hp": 100,
        "enemy_tower_hp": 55,
        "enemy": "uncat",
        "spawn_min": 5,
        "spawn_max": 9,
        "enemy_limit": 3,
        "tutorial": False,
        "rewards": ["mitosiscat"],
    },
    3: {
        "name": "1-3",
        "lanes": 3,
        "player_tower_hp": 100,
        "enemy_tower_hp": 85,
        "enemy": "uncat",
        "spawn_min": 2,
        "spawn_max": 4,
        "enemy_limit": 6,
        "tutorial": False,
        "rewards": ["bananat"],
    },
}

def get_unlocked_level(completed):
    return min(3, len(completed) + 1)
