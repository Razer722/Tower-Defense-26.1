TURRET_DATA = {
    "basic": [  # Shot by shot
        {"range": 125, "cooldown": 700, "cost": 200, "damage": 5},
        {"range": 150, "cooldown": 500, "cost": 300, "damage": 7},
        {"range": 175, "cooldown": 300, "cost": 400, "damage": 10},
        {"range": 200, "cooldown": 300, "cost": 500, "damage": 12},
    ],
    "sniper": [  # Best for bosses
        {"range": 350, "cooldown": 1500, "cost": 250, "damage": 25},
        {"range": 400, "cooldown": 1200, "cost": 350, "damage": 35},
    ],
    "bomb": [
        {"range": 100, "cooldown": 1000, "cost": 300, "damage": 10},
        {"range": 150, "cooldown": 800, "cost": 400, "damage": 7},
        {"range": 175, "cooldown": 700, "cost": 500, "damage": 15},
        {"range": 200, "cooldown": 600, "cost": 600, "damage": 20},
    ],
    "ice": [{  # Slows enemies
        "range": 150, "cooldown": 800, "cost": 400, "damage": 2},
        {"range": 200, "cooldown": 600, "cost": 500, "damage": 4},
        {"range": 250, "cooldown": 400, "cost": 600, "damage": 6},
        {"range": 300, "cooldown": 200, "cost": 700, "damage": 8}
    ],
    "tesla": [  # arcs to multiple targets
        {"range": 150, "cooldown": 10, "cost": 400, "damage": 0.01},
        {"range": 250, "cooldown": 10, "cost": 500, "damage": 0.02},
        {"range": 300, "cooldown": 10, "cost": 600, "damage": 0.03},
        {"range": 350, "cooldown": 10, "cost": 700, "damage": 0.1}
    ],
    "laser": [  # High fire rate, low damage
        {"range": 150, "cooldown": 30, "cost": 400, "damage": 0.5},
        {"range": 200, "cooldown": 20, "cost": 500, "damage": 1},
        {"range": 250, "cooldown": 10, "cost": 600, "damage": 1.5},
        {"range": 350, "cooldown": 5, "cost": 700, "damage": 2}
    ],
    "poison": [  # Slows enemies
        {"range": 100, "cooldown": 800, "cost": 400, "damage": 2},
        {"range": 125, "cooldown": 600, "cost": 500, "damage": 4},
        {"range": 150, "cooldown": 400, "cost": 600, "damage": 6},
        {"range": 200, "cooldown": 200, "cost": 700, "damage": 8}
    ],
    "shockwave": [
        {"range": 300, "cooldown": 30000, "cost": 5000, "damage": 20},
        {"range": 400, "cooldown": 25550, "cost": 6000, "damage": 30},
        {"range": 550, "cooldown": 400, "cost": 7000, "damage": 40},
        {"range": 800, "cooldown": 200, "cost": 8000, "damage": 50}
    ],  # Global range, slow reload
    "minigun": [{"range": 180, "cooldown": 50, "cost": 700, "damage": 2}],  # Rapid fire
    "flamethrower": [{"range": 120, "cooldown": 200, "cost": 1000, "damage": 2}],  # Area of effect
    "cannon": [{"range": 200, "cooldown": 1500, "cost": 450, "damage": 20}]  # Heavy physical hitter
}
