import random
import pygame
from lvl import LEVELS, get_unlocked_level

DARK = (26, 26, 26)
GREEN = (65, 185, 75)
WHITE = (255, 255, 255)
RED = (205, 55, 55)

class WorldMap:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.equip_rect = pygame.Rect(20, height - 75, 145, 50)
        self.level_rects = []
        self.offset = 0
        self.point_shifts = [random.randint(-10, 10) for _ in range(3)]

    def _positions(self):
        points = []
        for index, shift in enumerate(self.point_shifts):
            x = 180 + index * 300
            y = 300 + shift
            points.append((x, y))
        return points

    def handle_event(self, event, completed):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.equip_rect.collidepoint(event.pos):
                return "equip"
            for i, rect in enumerate(self.level_rects, start=1):
                if rect.collidepoint(event.pos):
                    return i

    def draw(self, screen, completed):
        screen.fill((80, 190, 85))
        font = pygame.font.SysFont("Arial", 30)
        screen.blit(font.render("WORLD MAP", True, DARK), (25, 20))

        points = self._positions()
        if len(points) > 1:
            pygame.draw.lines(screen, (220, 230, 130), False, points, 12)

        unlocked = get_unlocked_level(completed)
        self.level_rects = []
        for index, (x, y) in enumerate(points, start=1):
            rect = pygame.Rect(x - 35, y - 35, 70, 70)
            self.level_rects.append(rect)
            is_open = index <= unlocked
            color = (245, 220, 95) if is_open else (120, 125, 120)
            pygame.draw.circle(screen, color, (x, y), 35)
            pygame.draw.circle(screen, DARK, (x, y), 35, 3)
            number = font.render(str(index), True, DARK)
            screen.blit(number, number.get_rect(center=(x, y)))
            small = pygame.font.SysFont("Arial", 17).render(LEVELS[index]["name"], True, DARK)
            screen.blit(small, small.get_rect(center=(x, y + 52)))
            if index in completed:
                pygame.draw.circle(screen, (255, 255, 255), (x + 24, y - 24), 9)

        pygame.draw.rect(screen, RED, self.equip_rect, border_radius=7)
        equip_font = pygame.font.SysFont("Arial", 23)
        screen.blit(equip_font.render("EQUIP!", True, WHITE), (self.equip_rect.x + 25, self.equip_rect.y + 10))
