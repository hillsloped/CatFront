
import os
import sys
import asyncio
import pygame

GAME_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "game")
ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

sys.path.insert(0, GAME_DIR)

from menus import HomeMenu, EquipMenu, SettingsMenu
from world import WorldMap
from battle import Battle
from lvl import LEVELS, get_unlocked_level
from stats import load_sprite
from save_data import (
    load_slots,
    get_active_slot,
    set_active_slot,
    create_save,
    overwrite_save,
    reset_save,
    load_save
)

pygame.init()

WIDTH, HEIGHT = 1000, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("CatFront")
clock = pygame.time.Clock()

BG = (207, 208, 108)

save_slots_data = load_slots()
active_slot = get_active_slot()
active_save = load_save(save_slots_data, active_slot) if active_slot is not None else None

if active_save is None:
    active_slot = None
    set_active_slot(None)
    owned_cats = {"cat"}
    loadout = ["cat"] + [None] * 9
    completed_levels = set()
else:
    owned_cats = set(active_save["owned_cats"])
    loadout = active_save["loadout"]
    completed_levels = set(active_save["completed_levels"])

screen_name = "home"
selected_level = None
selected_save_slot = None
battle = None

home_menu = HomeMenu(WIDTH, HEIGHT)
settings_menu = SettingsMenu(WIDTH, HEIGHT)
equip_menu = EquipMenu(WIDTH, HEIGHT)
world_map = WorldMap(WIDTH, HEIGHT)


def draw_text(surface, message, x, y, color=(25, 25, 25), size=24):
    font = pygame.font.SysFont("Arial", size)
    surface.blit(font.render(message, True, color), (x, y))


async def main():
    global screen_name, selected_level, battle
    global selected_save_slot, active_slot
    global owned_cats, loadout, completed_levels

    running = True

    while running:
        dt = min(clock.tick(60) / 1000, 0.05)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if screen_name == "home":
                action = home_menu.handle_event(event)

                if action == "play":
                    screen_name = "world" if active_slot is not None else "settings"
                elif action == "settings":
                    screen_name = "settings"

            elif screen_name == "settings":
                action = settings_menu.handle_event(
                    event, save_slots_data, selected_save_slot
                )

                if action == "back":
                    screen_name = "home"

                elif isinstance(action, tuple):
                    command, index = action

                    if index is not None:
                        if command == "select":
                            selected_save_slot = index

                        elif command == "new":
                            create_save(save_slots_data, index)

                        elif command == "load":
                            data = load_save(save_slots_data, index)

                            if data is not None:
                                active_slot = index
                                owned_cats = set(data["owned_cats"])
                                loadout = data["loadout"]
                                completed_levels = set(data["completed_levels"])
                                screen_name = "world"

                        elif command == "overwrite":
                            progress = {
                                "owned_cats": owned_cats,
                                "loadout": loadout,
                                "completed_levels": completed_levels
                            }
                            overwrite_save(save_slots_data, index, progress)

                        elif command == "reset":
                            reset_save(save_slots_data, index)

                            if active_slot == index:
                                active_slot = None
                                owned_cats = {"cat"}
                                loadout = ["cat"] + [None] * 9
                                completed_levels = set()

            elif screen_name == "world":
                action = world_map.handle_event(event, completed_levels)

                if action == "equip":
                    screen_name = "equip"

                elif isinstance(action, int):
                    max_level = get_unlocked_level(completed_levels)

                    if action <= max_level:
                        selected_level = action
                        battle = Battle(
                            WIDTH, HEIGHT, LEVELS[action], loadout, ASSET_DIR
                        )
                        screen_name = "battle"

            elif screen_name == "equip":
                action = equip_menu.handle_event(event, owned_cats, loadout)

                if action == "back":
                    screen_name = "world"

            elif screen_name == "battle":
                action = battle.handle_event(event)

                if action == "exit":
                    screen_name = "world"

                elif action == "victory":
                    completed_levels.add(selected_level)

                    for reward in LEVELS[selected_level].get("rewards", []):
                        owned_cats.add(reward)

                    screen_name = "world"

        screen.fill(BG)

        if screen_name == "home":
            home_menu.draw(screen, ASSET_DIR)

        elif screen_name == "settings":
            settings_menu.draw(screen, save_slots_data, selected_save_slot)

        elif screen_name == "world":
            world_map.draw(screen, completed_levels)

        elif screen_name == "equip":
            equip_menu.draw(screen, owned_cats, loadout, ASSET_DIR)

        elif screen_name == "battle":
            battle.update(dt)
            battle.draw(screen)

            if battle.result == "defeat":
                draw_text(
                    screen,
                    "Your tower was destroyed! Press ESC to return.",
                    210, 300, (150, 25, 25), 26
                )

            elif battle.result == "victory":
                draw_text(
                    screen,
                    "Stage cleared! Press ENTER to continue.",
                    290, 300, (20, 100, 30), 26
                )

        pygame.display.flip()
        await asyncio.sleep(0)

    pygame.quit()


asyncio.run(main())
