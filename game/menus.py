import pygame
from stats import load_sprite, CAT_DATA

DARK = (26, 26, 26)
GREEN = (68, 202, 77)
WHITE = (255, 255, 255)
RED = (205, 55, 55)

def label(surface, text, pos, size=24, color=DARK):
    font = pygame.font.SysFont("Arial", size)
    surface.blit(font.render(text, True, color), pos)


class HomeMenu:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.play_rect = pygame.Rect(width // 2 - 120, 370, 240, 58)
        self.settings_rect = pygame.Rect(width // 2 - 120, 445, 240, 48)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.play_rect.collidepoint(event.pos):
                return "play"
            if self.settings_rect.collidepoint(event.pos):
                return "settings"

    def draw(self, screen, asset_dir):
        logo = load_sprite("logo", asset_dir, size=(350, 205))
        screen.blit(logo, logo.get_rect(center=(self.width // 2, 190)))

        pygame.draw.rect(screen, GREEN, self.play_rect, border_radius=8)
        label(screen, "PLAY", (self.play_rect.x + 83, self.play_rect.y + 12), 30, WHITE)

        pygame.draw.rect(screen, DARK, self.settings_rect, border_radius=8)
        label(screen, "SETTINGS", (self.settings_rect.x + 58, self.settings_rect.y + 10), 24, WHITE)


class SettingsMenu:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.back_rect = pygame.Rect(20, 20, 110, 42)
        self.slot_rects = [
            pygame.Rect(250, 130 + i * 65, 500, 55)
            for i in range(5)
        ]
        self.buttons = {
            "load": pygame.Rect(170, 500, 120, 48),
            "new": pygame.Rect(310, 500, 120, 48),
            "overwrite": pygame.Rect(450, 500, 120, 48),
            "reset": pygame.Rect(590, 500, 120, 48)
        }

    def handle_event(self, event, slots, selected_slot):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                return "back"

            for i, rect in enumerate(self.slot_rects):
                if rect.collidepoint(event.pos):
                    return ("select", i)

            for action, rect in self.buttons.items():
                if rect.collidepoint(event.pos):
                    return (action, selected_slot)

    def draw(self, screen, slots, selected_slot):
        label(screen, "SETTINGS - SAVE SLOTS", (330, 55), 30)

        pygame.draw.rect(screen, RED, self.back_rect, border_radius=6)
        label(screen, "BACK", (43, 27), 20, WHITE)

        for i, rect in enumerate(self.slot_rects):
            selected = selected_slot == i
            background = GREEN if selected else (245, 245, 220)

            pygame.draw.rect(screen, background, rect, border_radius=6)
            pygame.draw.rect(screen, DARK, rect, 2, border_radius=6)

            if slots[i] is None:
                status = "Empty"
            else:
                count = len(slots[i].get("completed_levels", []))
                status = f"{count} levels completed"

            label(screen, f"SLOT {i + 1} - {status}", (rect.x + 18, rect.y + 15), 21)

        for action, rect in self.buttons.items():
            pygame.draw.rect(screen, DARK, rect, border_radius=6)
            label(screen, action.upper(), (rect.x + 12, rect.y + 13), 17, WHITE)


class EquipMenu:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.back_rect = pygame.Rect(20, 20, 110, 42)
        self.slot_rects = [pygame.Rect(35 + i * 91, 115, 78, 90) for i in range(10)]
        self.card_rects = []
        self.dragging = None
        self.drag_origin = None
        self.scroll = 0

    def _available(self, owned, loadout):
        return sorted(owned)

    def handle_event(self, event, owned, loadout):
        if event.type == pygame.MOUSEWHEEL:
            self.scroll = max(0, self.scroll - event.y * 35)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                return "back"
            for i, rect in enumerate(self.slot_rects):
                if rect.collidepoint(event.pos) and loadout[i]:
                    self.dragging = loadout[i]
                    self.drag_origin = ("slot", i)
                    return
            for i, rect in enumerate(self.card_rects):
                if rect.collidepoint(event.pos):
                    name = self._available(owned, loadout)[i]
                    self.dragging = name
                    self.drag_origin = ("list", i)
                    return

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.dragging:
            target_slot = next((i for i, rect in enumerate(self.slot_rects) if rect.collidepoint(event.pos)), None)
            if target_slot is not None:
                if self.drag_origin[0] == "slot":
                    old_slot = self.drag_origin[1]
                    loadout[old_slot] = None
                if self.dragging not in loadout or self.drag_origin[0] == "slot":
                    loadout[target_slot] = self.dragging
            elif self.drag_origin[0] == "slot":
                loadout[self.drag_origin[1]] = None
            self.dragging = None
            self.drag_origin = None

    def draw(self, screen, owned, loadout, asset_dir):
        label(screen, "EQUIPMENT", (390, 35), 32)
        pygame.draw.rect(screen, RED, self.back_rect, border_radius=6)
        label(screen, "BACK", (43, 27), 20, WHITE)

        label(screen, "YOUR LOADOUT - 10 SLOTS", (35, 82), 20)
        for i, rect in enumerate(self.slot_rects):
            pygame.draw.rect(screen, (245, 245, 220), rect, border_radius=5)
            pygame.draw.rect(screen, DARK, rect, 2, border_radius=5)
            if loadout[i]:
                sprite = load_sprite(loadout[i], asset_dir, size=(55, 55))
                screen.blit(sprite, sprite.get_rect(center=(rect.centerx, rect.y + 40)))
                label(screen, loadout[i], (rect.x + 3, rect.bottom - 23), 12)
            else:
                label(screen, str(i + 1), (rect.centerx - 4, rect.centery - 10), 18)

        label(screen, "OWNED CATS - DRAG INTO A SLOT", (35, 245), 20)
        self.card_rects = []
        available = self._available(owned, loadout)
        panel = pygame.Rect(30, 280, self.width - 60, 300)
        pygame.draw.rect(screen, (180, 185, 115), panel, border_radius=8)
        old_clip = screen.get_clip()
        screen.set_clip(panel)
        for i, name in enumerate(available):
            rect = pygame.Rect(45 + i * 125 - self.scroll, 305, 105, 145)
            self.card_rects.append(rect)
            pygame.draw.rect(screen, (245, 245, 220), rect, border_radius=6)
            pygame.draw.rect(screen, DARK, rect, 2, border_radius=6)
            sprite = load_sprite(name, asset_dir, size=(75, 75))
            screen.blit(sprite, sprite.get_rect(center=(rect.centerx, rect.y + 53)))
            label(screen, name, (rect.x + 5, rect.y + 105), 15)
        screen.set_clip(old_clip)

        if self.dragging:
            mx, my = pygame.mouse.get_pos()
            sprite = load_sprite(self.dragging, asset_dir, size=(60, 60))
            screen.blit(sprite, sprite.get_rect(center=(mx, my)))
