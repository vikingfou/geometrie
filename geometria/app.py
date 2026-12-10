"""Boucle de jeu pygame : entrées, mise à jour, rendu."""

import math
import random

import pygame

from . import config, screens, worlds
from .camera import Camera
from .entities import Player
from .game_state import GameState

MOVE_KEYS = {
    pygame.K_z: "up",
    pygame.K_w: "up",
    pygame.K_UP: "up",
    pygame.K_q: "left",
    pygame.K_a: "left",
    pygame.K_LEFT: "left",
    pygame.K_s: "down",
    pygame.K_DOWN: "down",
    pygame.K_d: "right",
    pygame.K_RIGHT: "right",
}


class App:
    def __init__(self):
        pygame.init()
        self.surface = pygame.display.set_mode(
            (config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
        )
        pygame.display.set_caption("GEOMETRIA — UNE VIE")
        self.clock = pygame.time.Clock()
        self.font_hud = pygame.font.SysFont("helvetica", 15)
        self.font_hint = pygame.font.SysFont("helvetica", 13)
        self.font_float = pygame.font.SysFont("helvetica", 15)
        self.font_label = pygame.font.SysFont("helvetica", 12)
        self.font_message = pygame.font.SysFont("helvetica", 20, bold=True)
        self.font_title = pygame.font.SysFont("helvetica", 46, bold=True)
        self.font_subtitle = pygame.font.SysFont("helvetica", 18)
        self.font_text = pygame.font.SysFont("helvetica", 16)
        self.state = GameState()
        self.screen = "menu"
        self.buttons = []
        self.walls = []
        self.enemies = []
        self.portals = []
        self.interactables = []
        self.decorations = []
        self.floaters = []
        self.message = None
        self.message_until = 0.0
        self.player = None
        self.boss = None
        self.boss_spawned = False
        self.victory = False
        self.portal_cd = 0.0
        self.elapsed = 0.0
        self.camera = Camera(config.WORLD_WIDTH, config.WORLD_HEIGHT)
        self.running = True
        screens.show_menu(self)

    def run(self):
        while self.running:
            dt = min(self.clock.tick(config.FPS) / 1000.0, 0.05)
            self.elapsed += dt
            self.handle_events()
            if self.screen in ("world", "dungeon"):
                self.update_game(dt)
                if self.screen in ("world", "dungeon"):
                    self.draw_game()
            elif self.screen == "menu":
                screens.draw_menu(self)
            elif self.screen == "death":
                screens.draw_death(self)
            pygame.display.flip()
        pygame.quit()

    def clear_screen(self):
        self.buttons = []
        self.walls = []
        self.enemies = []
        self.portals = []
        self.interactables = []
        self.decorations = []
        self.floaters = []
        self.message = None
        self.player = None
        self.boss = None
        self.boss_spawned = False
        self.victory = False

    def show_menu(self):
        self.clear_screen()
        screens.show_menu(self)

    def new_run(self):
        self.state.reset_run()
        self.enter_world()

    def enter_world(self):
        worlds.build(self, dungeon=False)

    def enter_dungeon(self):
        worlds.build(self, dungeon=True)

    def on_player_death(self):
        self.state.save()
        self.clear_screen()
        screens.show_death(self)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if self.screen not in ("world", "dungeon"):
                    continue
                if event.key == pygame.K_SPACE:
                    if self.player:
                        self.player.try_attack(self)
                elif event.key == pygame.K_e:
                    self.try_interact()
                elif event.key == pygame.K_ESCAPE:
                    self.show_menu()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.screen in ("menu", "death"):
                    for button in self.buttons:
                        if button.rect.collidepoint(event.pos):
                            button.command()
                            break
                elif self.player:
                    self.player.try_attack(self)

    def try_interact(self):
        for item in self.interactables:
            if (
                math.hypot(item["x"] - self.player.x, item["y"] - self.player.y) <= 90
            ):
                item["handler"]()
                return

    def damage_player(self):
        player = self.player
        if player.invuln > 0:
            return
        if random.random() < self.state.block_chance:
            player.invuln = 0.5
            self.add_floater(player.x, player.y - 40, "PARADE !", config.COLOR_GOLD)
            return
        if self.state.consume_spare_life():
            player.invuln = config.INVULN_TIME
            self.add_floater(player.x, player.y - 40, "VIE PERDUE", "#ff8040")
            return
        self.on_player_death()

    def add_floater(self, x, y, text, color):
        self.floaters.append({"x": x, "y": y, "text": text, "color": color, "t": 0.0})

    def show_message(self, text):
        self.message = text
        self.message_until = self.elapsed + 3.0

    def npc_talk(self):
        state = self.state
        if state.quest_done:
            self.show_message(
                "PNJ : Le donjon n'a plus de secret pour toi. Le niveau 120 t'attend."
            )
        elif state.has_title:
            self.show_message(
                "PNJ : Tu portes le titre. Un seul adversaire peut te détrôner."
            )
        else:
            self.show_message(
                "PNJ : Élimine %d ennemis dans le donjon. Récompense : %d éclats. "
                "Progression : %d/%d"
                % (
                    config.QUEST_TARGET,
                    config.QUEST_REWARD,
                    min(state.dungeon_kills, config.QUEST_TARGET),
                    config.QUEST_TARGET,
                )
            )

    def use_forge(self):
        if self.state.buy_upgrade():
            self.show_message("FORGE : Amélioration ! ATQ +3, DEF +1.")
        else:
            self.show_message(
                "FORGE : Pas assez d'éclats (%d requis)." % config.UPGRADE_COST
            )

    def update_game(self, dt):
        pressed = pygame.key.get_pressed()
        actions = {action for key, action in MOVE_KEYS.items() if pressed[key]}
        self.player.update(dt, actions, self)
        self.camera.follow(self.player.x, self.player.y, dt)
        for enemy in list(self.enemies):
            if self.screen not in ("world", "dungeon"):
                return
            enemy.update(dt, self)
        if self.portal_cd > 0:
            self.portal_cd -= dt
        else:
            for portal in self.portals:
                if (
                    math.hypot(
                        portal["x"] - self.player.x, portal["y"] - self.player.y
                    )
                    < portal["radius"] + 26
                ):
                    if portal["target"] == "dungeon":
                        self.enter_dungeon()
                    else:
                        self.enter_world()
                    return
        if (
            self.screen == "dungeon"
            and self.boss_spawned
            and not self.victory
            and self.boss not in self.enemies
        ):
            self.victory = True
            self.state.save()
            self.show_message("BOSS VAINCU — TITRE OBTENU")
        for floater in self.floaters:
            floater["t"] += dt
            floater["y"] -= 60 * dt
        self.floaters = [f for f in self.floaters if f["t"] < 0.8]

    def draw_game(self):
        surface = self.surface
        dungeon = self.screen == "dungeon"
        surface.fill(config.COLOR_BG_DUNGEON if dungeon else config.COLOR_BG_WORLD)
        for decoration in self.decorations:
            points = self._to_screen_poly(decoration["points"])
            pygame.draw.polygon(surface, decoration["color"], points)
        for portal in self.portals:
            x, y = self.camera.apply(portal["x"], portal["y"])
            radius = portal["radius"]
            pygame.draw.circle(surface, config.COLOR_PORTAL, (int(x), int(y)), int(radius))
            label = self.font_label.render(portal["label"], True, "#d9c2ff")
            surface.blit(label, label.get_rect(center=(int(x), int(y - radius - 14))))
        for item in self.interactables:
            points = self._to_screen_poly(item["points"])
            pygame.draw.polygon(surface, item["color"], points)
            x, y = self.camera.apply(item["x"], item["y"])
            label = self.font_label.render(item["label"], True, config.COLOR_TEXT)
            surface.blit(label, label.get_rect(center=(int(x), int(y - 44))))
            if math.hypot(item["x"] - self.player.x, item["y"] - self.player.y) <= 90:
                prompt = self.font_label.render(item["prompt"], True, config.COLOR_GOLD)
                surface.blit(prompt, prompt.get_rect(center=(int(x), int(y + 44))))
        wall_color = config.COLOR_WALL_DUNGEON if dungeon else config.COLOR_WALL_WORLD
        for wall in self.walls:
            x, y = self.camera.apply(wall.x1, wall.y1)
            pygame.draw.rect(
                surface,
                wall_color,
                pygame.Rect(int(x), int(y), int(wall.x2 - wall.x1), int(wall.y2 - wall.y1)),
            )
        for enemy in self.enemies:
            self.draw_enemy(enemy)
        if self.player:
            self.draw_player()
        for floater in self.floaters:
            x, y = self.camera.apply(floater["x"], floater["y"])
            label = self.font_float.render(floater["text"], True, floater["color"])
            surface.blit(label, label.get_rect(center=(int(x), int(y))))
        if self.message and self.elapsed < self.message_until:
            label = self.font_message.render(self.message, True, "#ffffff")
            surface.blit(
                label, label.get_rect(center=(config.WINDOW_WIDTH / 2, 80))
            )
        else:
            self.message = None
        self.draw_hud()

    def _to_screen_poly(self, flat_points):
        return [
            self.camera.apply(x, y)
            for x, y in zip(flat_points[::2], flat_points[1::2])
        ]

    def draw_enemy(self, enemy):
        color = "#ffffff" if enemy.flash > 0 else enemy.color
        sides = 6 if enemy.is_boss else 3
        rotation = 0 if enemy.is_boss else -90
        flat = worlds.polygon_points(enemy.x, enemy.y, enemy.radius, sides, rotation)
        pygame.draw.polygon(self.surface, color, self._to_screen_poly(flat))
        if enemy.label:
            x, y = self.camera.apply(enemy.x, enemy.y - enemy.radius - 14)
            label = self.font_label.render(enemy.label, True, config.COLOR_TEXT)
            self.surface.blit(label, label.get_rect(center=(int(x), int(y))))

    def draw_player(self):
        player = self.player
        visible = player.invuln <= 0 or int(player.invuln * 10) % 2 == 0
        if visible:
            color = (
                config.COLOR_MURDERER_PLAYER
                if self.state.is_murderer
                else config.COLOR_PLAYER
            )
            x, y = self.camera.apply(player.x, player.y)
            pygame.draw.rect(
                self.surface,
                color,
                pygame.Rect(
                    int(x - player.half),
                    int(y - player.half),
                    config.PLAYER_SIZE,
                    config.PLAYER_SIZE,
                ),
            )
        if player.attack_fx_timer > 0:
            span = int(config.ATTACK_RANGE)
            fx = pygame.Surface((span * 2, span * 2), pygame.SRCALPHA)
            base = math.atan2(player.facing[1], player.facing[0])
            points = [(span, span)]
            for i in range(11):
                angle = base + math.radians(-40 + 80 * i / 10)
                points.append(
                    (
                        span + math.cos(angle) * config.ATTACK_RANGE * 0.8,
                        span + math.sin(angle) * config.ATTACK_RANGE * 0.8,
                    )
                )
            pygame.draw.polygon(fx, (255, 255, 255, 130), points)
            x, y = self.camera.apply(player.x, player.y)
            self.surface.blit(fx, (int(x - span), int(y - span)))

    def draw_hud(self):
        state = self.state
        parts = [
            "Vies supplémentaires : %d" % state.spare_lives,
            "ATQ %d" % state.attack,
            "DEF %d (parade %d%%)" % (state.defense, int(state.block_chance * 100)),
            "Éclats : %d" % state.shards,
        ]
        if state.has_title:
            parts.append("TITRE OBTENU")
        if state.is_murderer:
            parts.append("MEURTRIER")
        label = self.font_hud.render("  |  ".join(parts), True, "#ffffff")
        self.surface.blit(label, (16, 14))
        hint = self.font_hint.render(
            "ZQSD / WASD / Flèches : se déplacer    |    "
            "Espace / Clic : attaquer    |    E : interagir    |    Échap : menu",
            True,
            config.COLOR_HINT,
        )
        self.surface.blit(
            hint, hint.get_rect(center=(config.WINDOW_WIDTH / 2, config.WINDOW_HEIGHT - 24))
        )
