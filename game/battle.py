import random
import pygame
from stats import CAT_DATA, ENEMY_DATA, load_sprite

DARK = (25, 25, 25)
GREEN = (70, 190, 80)
RED = (190, 55, 55)
WHITE = (255, 255, 255)
GOLD = (245, 205, 70)

class Unit:
    def __init__(self, name, team, lane, x, stats, asset_dir):
        self.name = name
        self.team = team
        self.lane = lane
        self.x = float(x)
        self.hp = stats["hp"]
        self.max_hp = stats["hp"]
        self.stats = stats
        self.attack_timer = 0
        self.attack_flash = 0
        self.sprite = load_sprite(name, asset_dir, (54, 54))
        self.alive = True
        self.did_split = False

    def update(self, dt, enemies, enemy_tower_x, friendly_tower_x, on_split=None):
        if not self.alive:
            return
        self.attack_timer = max(0, self.attack_timer - dt)
        self.attack_flash = max(0, self.attack_flash - dt)
        direction = 1 if self.team == "player" else -1
        target = next((unit for unit in enemies if unit.alive and abs(unit.x - self.x) <= self.stats.get("range", 45)), None)

        tower_distance = abs((enemy_tower_x if self.team == "player" else friendly_tower_x) - self.x)
        if target:
            if self.attack_timer <= 0:
                target.hp -= self.stats["damage"]
                target.attack_flash = 0.18
                self.attack_timer = self.stats["attack_cooldown"]
                self.attack_flash = 0.18
                if target.hp <= 0:
                    target.alive = False
                    if target.team == "player" and target.name == "mitosiscat" and not target.did_split:
                        target.did_split = True
                        if on_split.get("split_callback"):
                            on_split["split_callback"](target.lane, target.x)
        elif tower_distance <= self.stats.get("range", 45):
            if self.attack_timer <= 0:
                if self.team == "player":
                    on_split["enemy_tower"] -= self.stats["damage"]
                else:
                    on_split["player_tower"] -= self.stats["damage"]
                self.attack_timer = self.stats["attack_cooldown"]
                self.attack_flash = 0.18
        else:
            self.x += direction * self.stats["speed"] * 13 * dt

        if self.team == "player" and self.name == "mitosiscat" and not self.did_split and self.hp <= 0:
            self.did_split = True
            if on_split.get("split_callback"):
                on_split["split_callback"](self.lane, self.x)

    def draw(self, screen, y):
        x = int(self.x)
        offset = -7 if self.attack_flash > 0 else 0
        screen.blit(self.sprite, self.sprite.get_rect(center=(x + offset, y)))
        bar = pygame.Rect(x - 25, y - 36, 50, 5)
        pygame.draw.rect(screen, RED, bar)
        fill = int(50 * max(0, self.hp) / self.max_hp)
        pygame.draw.rect(screen, GREEN, (bar.x, bar.y, fill, bar.height))

class Battle:
    def __init__(self, width, height, level, loadout, asset_dir):
        self.width = width
        self.height = height
        self.level = level
        self.asset_dir = asset_dir
        self.lanes = level["lanes"]
        self.player_tower_hp = level["player_tower_hp"]
        self.enemy_tower_hp = level["enemy_tower_hp"]
        self.money = 0
        self.money_timer = 0
        self.spawn_timer = random.uniform(level["spawn_min"], level["spawn_max"])
        self.spawn_count = 0
        self.units = []
        self.loadout = [name for name in loadout if name]
        self.deploy_timers = {name: 0 for name in self.loadout}
        self.selected_cat = None
        self.result = None
        self.elapsed = 0
        self.tutorial_step = 0
        self.tutorial_message = "Welcome! Wait for money to rise and deploy one of your Cats by clicking on it, then a column."
        self.column_rects = []
        self.exit_requested = False
        self.tower_left = 85
        self.tower_right = width - 85

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return "exit"
            if self.result == "victory" and event.key == pygame.K_RETURN:
                return "victory"
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.result is None:
            for i, rect in enumerate(self.column_rects):
                if rect.collidepoint(event.pos):
                    if self.selected_cat:
                        self.deploy(self.selected_cat, i)
                    return
            for name, rect in getattr(self, "cat_buttons", []):
                if rect.collidepoint(event.pos):
                    if self.deploy_timers.get(name, 0) <= 0:
                        self.selected_cat = name
                    return

    def deploy(self, name, lane):
        stats = CAT_DATA[name]
        if self.money < stats["cost"] or self.deploy_timers.get(name, 0) > 0:
            return
        self.money -= stats["cost"]
        self.deploy_timers[name] = stats["cooldown"]
        self.units.append(Unit(name, "player", lane, self.tower_left + 45, stats, self.asset_dir))
        self.selected_cat = None
        if self.level.get("tutorial") and self.tutorial_step == 0:
            self.tutorial_step = 1
            self.tutorial_message = "That's the main mechanic. You got this!"

    def spawn_enemy(self):
        active_enemies = sum(1 for unit in self.units if unit.team == "enemy" and unit.alive)
        if active_enemies >= self.level["enemy_limit"]:
            return
        lane = random.randrange(self.lanes)
        self.units.append(Unit("uncat", "enemy", lane, self.tower_right - 45, ENEMY_DATA["uncat"], self.asset_dir))
        self.spawn_count += 1

    def update(self, dt):
        if self.result:
            return
        self.elapsed += dt
        self.money_timer += dt
        while self.money_timer >= 0.1:
            self.money += 1
            self.money_timer -= 0.1

        for name in self.deploy_timers:
            self.deploy_timers[name] = max(0, self.deploy_timers[name] - dt)

        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            self.spawn_enemy()
            self.spawn_timer = random.uniform(self.level["spawn_min"], self.level["spawn_max"])

        tower_state = {
            "enemy_tower": self.enemy_tower_hp,
            "player_tower": self.player_tower_hp,
            "split_callback": self._split_mitosis
        }
        for unit in list(self.units):
            opponents = [other for other in self.units if other.team != unit.team and other.alive and other.lane == unit.lane]
            unit.update(dt, opponents, self.tower_right - 35, self.tower_left + 35, tower_state)

        self.enemy_tower_hp = tower_state["enemy_tower"]
        self.player_tower_hp = tower_state["player_tower"]
        self.units = [unit for unit in self.units if unit.alive]

        if self.enemy_tower_hp <= 0:
            self.result = "victory"
        elif self.player_tower_hp <= 0:
            self.result = "defeat"

    def _split_mitosis(self, lane, x):
        if self.level["lanes"] <= 0:
            return
        stats = dict(CAT_DATA["mitosiscat"])
        stats["splits"] = False
        available = list(range(self.lanes))
        random.shuffle(available)
        for new_lane in available[:2]:
            self.units.append(Unit("mitosiscat", "player", new_lane, x, stats, self.asset_dir))

    def draw(self, screen):
        screen.fill((135, 205, 115))
        font = pygame.font.SysFont("Arial", 22)
        title = f"LEVEL {self.level['name']}   MONEY: ${self.money}"
        screen.blit(font.render(title, True, DARK), (20, 15))
        screen.blit(font.render(f"Your tower: {max(0, self.player_tower_hp)}", True, DARK), (20, 48))
        screen.blit(font.render(f"Enemy tower: {max(0, self.enemy_tower_hp)}", True, DARK), (self.width - 230, 48))

        field_top, field_bottom = 145, 485
        lane_height = (field_bottom - field_top) / self.lanes
        self.column_rects = []
        for lane in range(self.lanes):
            y = int(field_top + lane * lane_height)
            rect = pygame.Rect(self.tower_left + 35, y, self.tower_right - self.tower_left - 70, int(lane_height))
            self.column_rects.append(rect)
            pygame.draw.rect(screen, (170, 220, 145), rect)
            pygame.draw.line(screen, (100, 155, 90), (rect.left, rect.bottom), (rect.right, rect.bottom), 2)
            if self.selected_cat:
                pygame.draw.rect(screen, GOLD, rect, 3)

        pygame.draw.rect(screen, (100, 125, 155), (25, field_top, 60, field_bottom - field_top))
        pygame.draw.rect(screen, (155, 100, 100), (self.width - 85, field_top, 60, field_bottom - field_top))
        for lane in range(self.lanes):
            y = int(field_top + (lane + 0.5) * lane_height)
            pygame.draw.circle(screen, (235, 235, 235), (55, y), 17)
            pygame.draw.circle(screen, (235, 235, 235), (self.width - 55, y), 17)

        for unit in self.units:
            y = int(field_top + (unit.lane + 0.5) * lane_height)
            unit.draw(screen, y)

        self.cat_buttons = []
        names = self.loadout[:10]
        for i, name in enumerate(names):
            rect = pygame.Rect(18 + i * 96, 535, 86, 90)
            self.cat_buttons.append((name, rect))
            ready = self.deploy_timers.get(name, 0) <= 0
            color = (245, 245, 220) if ready else (150, 150, 140)
            pygame.draw.rect(screen, color, rect, border_radius=5)
            pygame.draw.rect(screen, GOLD if self.selected_cat == name else DARK, rect, 2, border_radius=5)
            from stats import load_sprite
            icon = load_sprite(name, self.asset_dir, (45, 45))
            screen.blit(icon, icon.get_rect(center=(rect.centerx, rect.y + 32)))
            small = pygame.font.SysFont("Arial", 13)
            screen.blit(small.render(name[:10], True, DARK), (rect.x + 3, rect.y + 55))
            cost = CAT_DATA[name]["cost"]
            screen.blit(small.render(f"${cost}", True, DARK), (rect.x + 3, rect.y + 72))

        if self.level.get("tutorial") and self.tutorial_step < 2:
            message = self.tutorial_message
            text = pygame.font.SysFont("Arial", 19).render(message, True, DARK)
            screen.blit(text, (120, 90))
        if self.result == "victory":
            pygame.draw.rect(screen, (245, 245, 220), (250, 275, 500, 90), border_radius=8)
        elif self.result == "defeat":
            pygame.draw.rect(screen, (245, 245, 220), (250, 275, 500, 90), border_radius=8)
