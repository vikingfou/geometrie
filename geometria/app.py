"""Boucle de jeu tkinter : navigation entre écrans, mise à jour et rendu."""

import math
import random
import time
import tkinter as tk

from . import config, screens, worlds
from .entities import Player
from .game_state import GameState

FONT = "Helvetica"

ACTION_KEYS = {
    "z": "up",
    "w": "up",
    "Up": "up",
    "q": "left",
    "a": "left",
    "Left": "left",
    "s": "down",
    "Down": "down",
    "d": "right",
    "Right": "right",
}


class App:
    def __init__(self, root):
        self.root = root
        root.title("GEOMETRIA — UNE VIE")
        root.resizable(False, False)
        self.canvas = tk.Canvas(
            root,
            width=config.WINDOW_WIDTH,
            height=config.WINDOW_HEIGHT,
            bg="#0b0b10",
            highlightthickness=0,
        )
        self.canvas.pack()
        self.state = GameState()
        self.actions = set()
        self.screen = "menu"
        self.widgets = []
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
        self.portal_cd = 0.0
        self.last_time = time.time()
        root.bind("<KeyPress>", self.on_key_press)
        root.bind("<KeyRelease>", self.on_key_release)
        self.canvas.bind("<Button-1>", self.on_click)
        self.show_menu()
        root.after(config.FRAME_DELAY_MS, self.run_frame)

    def clear_screen(self):
        self.canvas.delete("all")
        for widget in self.widgets:
            widget.destroy()
        self.widgets = []

    def show_menu(self):
        self.screen = "menu"
        self.clear_screen()
        self.walls = []
        self.enemies = []
        self.portals = []
        self.interactables = []
        self.decorations = []
        self.player = None
        screens.build_menu(self)

    def new_run(self):
        self.state.reset_run()
        self.enter_world()

    def enter_world(self):
        worlds.build(self, dungeon=False)
        self.portal_cd = 0.5

    def enter_dungeon(self):
        worlds.build(self, dungeon=True)
        self.portal_cd = 0.5

    def on_player_death(self):
        self.state.save()
        self.screen = "death"
        self.clear_screen()
        self.walls = []
        self.enemies = []
        self.portals = []
        self.interactables = []
        self.decorations = []
        self.player = None
        screens.build_death(self)

    def on_key_press(self, event):
        action = ACTION_KEYS.get(event.keysym)
        if action:
            self.actions.add(action)
            return
        if self.screen not in ("world", "dungeon"):
            return
        if event.keysym == "space":
            if self.player:
                self.player.try_attack(self)
        elif event.keysym == "e":
            self.try_interact()

    def on_key_release(self, event):
        action = ACTION_KEYS.get(event.keysym)
        if action:
            self.actions.discard(action)

    def on_click(self, event):
        if self.screen in ("world", "dungeon") and self.player:
            self.player.try_attack(self)

    def action_active(self, action):
        return action in self.actions

    def try_interact(self):
        for item in self.interactables:
            if math.hypot(item["x"] - self.player.x, item["y"] - self.player.y) <= 90:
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
        self.message = (text, time.time() + 3.0)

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

    def run_frame(self):
        now = time.time()
        dt = min(now - self.last_time, 0.05)
        self.last_time = now
        if self.screen in ("world", "dungeon"):
            self.update_game(dt)
            if self.screen in ("world", "dungeon"):
                self.draw_game()
        self.root.after(config.FRAME_DELAY_MS, self.run_frame)

    def update_game(self, dt):
        self.player.update(dt, self)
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
        canvas = self.canvas
        dungeon = self.screen == "dungeon"
        canvas.create_rectangle(
            0,
            0,
            config.WINDOW_WIDTH,
            config.WINDOW_HEIGHT,
            fill=config.COLOR_BG_DUNGEON if dungeon else config.COLOR_BG_WORLD,
            outline="",
        )
        for decoration in self.decorations:
            canvas.create_polygon(decoration["points"], fill=decoration["color"], outline="")
        for portal in self.portals:
            radius = portal["radius"]
            canvas.create_oval(
                portal["x"] - radius,
                portal["y"] - radius,
                portal["x"] + radius,
                portal["y"] + radius,
                fill=config.COLOR_PORTAL,
                outline="",
            )
            canvas.create_text(
                portal["x"],
                portal["y"] - radius - 14,
                text=portal["label"],
                fill="#d9c2ff",
                font=(FONT, 14),
            )
        for item in self.interactables:
            canvas.create_polygon(item["points"], fill=item["color"], outline="")
            canvas.create_text(
                item["x"],
                item["y"] - 44,
                text=item["label"],
                fill=config.COLOR_TEXT,
                font=(FONT, 12),
            )
            if (
                self.player
                and math.hypot(item["x"] - self.player.x, item["y"] - self.player.y)
                <= 90
            ):
                canvas.create_text(
                    item["x"],
                    item["y"] + 44,
                    text=item["prompt"],
                    fill=config.COLOR_GOLD,
                    font=(FONT, 13),
                )
        wall_color = config.COLOR_WALL_DUNGEON if dungeon else config.COLOR_WALL_WORLD
        for wall in self.walls:
            canvas.create_rectangle(
                wall.x1, wall.y1, wall.x2, wall.y2, fill=wall_color, outline=""
            )
        for enemy in self.enemies:
            self.draw_enemy(enemy)
        if self.player:
            self.draw_player()
        for floater in self.floaters:
            canvas.create_text(
                floater["x"],
                floater["y"],
                text=floater["text"],
                fill=floater["color"],
                font=(FONT, 15),
            )
        if self.message and time.time() < self.message[1]:
            canvas.create_text(
                config.WINDOW_WIDTH / 2,
                80,
                text=self.message[0],
                fill="#ffffff",
                font=(FONT, 20),
                justify="center",
                width=900,
            )
        else:
            self.message = None
        self.draw_hud()

    def draw_enemy(self, enemy):
        canvas = self.canvas
        color = "#ffffff" if enemy.flash > 0 else enemy.color
        if enemy.is_boss:
            points = worlds.polygon_points(enemy.x, enemy.y, enemy.radius, 6)
        else:
            points = worlds.polygon_points(enemy.x, enemy.y, enemy.radius, 3, -90)
        canvas.create_polygon(points, fill=color, outline="")
        if enemy.label:
            canvas.create_text(
                enemy.x,
                enemy.y - enemy.radius - 14,
                text=enemy.label,
                fill=config.COLOR_TEXT,
                font=(FONT, 12),
            )

    def draw_player(self):
        canvas = self.canvas
        player = self.player
        visible = player.invuln <= 0 or int(player.invuln * 10) % 2 == 0
        if visible:
            color = (
                config.COLOR_MURDERER_PLAYER
                if self.state.is_murderer
                else config.COLOR_PLAYER
            )
            canvas.create_rectangle(
                player.x - player.half,
                player.y - player.half,
                player.x + player.half,
                player.y + player.half,
                fill=color,
                outline="",
            )
        if player.attack_fx_timer > 0:
            span = config.ATTACK_RANGE
            facing_deg = math.degrees(math.atan2(-player.facing[1], player.facing[0]))
            canvas.create_arc(
                player.x - span,
                player.y - span,
                player.x + span,
                player.y + span,
                start=facing_deg - 40,
                extent=80,
                style=tk.PIESLICE,
                fill="#ffffff",
                outline="",
            )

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
        self.canvas.create_text(
            16,
            14,
            text="  |  ".join(parts),
            anchor="nw",
            fill="#ffffff",
            font=(FONT, 15),
        )
        self.canvas.create_text(
            config.WINDOW_WIDTH / 2,
            config.WINDOW_HEIGHT - 24,
            text="ZQSD / WASD / Flèches : se déplacer    |    "
            "Espace / Clic : attaquer    |    E : interagir",
            fill=config.COLOR_HINT,
            font=(FONT, 13),
        )
