import os
import pygame

CAT_DATA = {
    "cat": {
        "hp": 10, "speed": 5, "cooldown": 2, "attack_cooldown": 1,
        "damage": 1, "cost": 50, "range": 45
    },
    "shieldcat": {
        "hp": 20, "speed": 2, "cooldown": 3, "attack_cooldown": 3,
        "damage": 2, "cost": 75, "range": 50
    },
    "mitosiscat": {
        "hp": 2, "speed": 6, "cooldown": 7, "attack_cooldown": 1,
        "damage": 3, "cost": 60, "range": 48, "splits": True
    },
    "bananat": {
        "hp": 12, "speed": 2, "cooldown": 15, "attack_cooldown": 5,
        "damage": 5, "splash_damage": 2, "cost": 100, "range": 65
    },
}

ENEMY_DATA = {
    "uncat": {
                "hp": 10, "speed": 5, "attack_cooldown": 2,
                "damage": 1, "range": 45
            },
    "THECAT": {
                "hp": 10, "speed": 1, "attack_cooldown": 0.3,
                "damage": 1, "range": 50
            },
    "unapplecat": {
            "hp": 10, "speed": 6, "attack_cooldown": 3,
            "damage": 2, "range": 45
        }
}

def load_sprite(name, asset_dir, size=(64, 64)):
    path = os.path.join(asset_dir, f"{name}.png")
    try:
        image = pygame.image.load(path).convert_alpha()
        return pygame.transform.smoothscale(image, size)
    except (pygame.error, FileNotFoundError):
        image = pygame.Surface(size, pygame.SRCALPHA)
        color = (245, 245, 245) if name == "logo" else (235, 170, 90)
        pygame.draw.ellipse(image, color, image.get_rect().inflate(-4, -4))
        pygame.draw.ellipse(image, (35, 35, 35), image.get_rect().inflate(-4, -4), 2)
        font = pygame.font.SysFont("Arial", max(10, size[1] // 6), bold=True)
        text = font.render(name[:8], True, (25, 25, 25))
        image.blit(text, text.get_rect(center=(size[0] // 2, size[1] // 2)))
        return image
