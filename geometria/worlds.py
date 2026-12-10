"""Construction des niveaux : monde ouvert et donjon."""

import math
import random

from . import config
from .camera import Camera
from .entities import Enemy, Player


class Wall:
    def __init__(self, x1, y1, x2, y2):
        self.x1 = x1
        self.y1 = y1
        self.x2 = x2
        self.y2 = y2


def polygon_points(cx, cy, radius, sides, rotation=0.0):
    points = []
    for i in range(sides):
        angle = 2 * math.pi * i / sides + math.radians(rotation)
        points.append(cx + radius * math.cos(angle))
        points.append(cy + radius * math.sin(angle))
    return points


def add_wall(app, x1, y1, x2, y2):
    app.walls.append(Wall(x1, y1, x2, y2))


def add_decoration(app, cx, cy, radius, sides, rotation, color):
    app.decorations.append(
        {"points": polygon_points(cx, cy, radius, sides, rotation), "color": color}
    )


def build(app, dungeon):
    app.clear_screen()
    app.portal_cd = 0.5
    if dungeon:
        app.screen = "dungeon"
        app.camera = Camera(config.DUNGEON_WIDTH, config.DUNGEON_HEIGHT)
        _build_dungeon(app)
    else:
        app.screen = "world"
        app.camera = Camera(config.WORLD_WIDTH, config.WORLD_HEIGHT)
        _build_open_world(app)
    app.camera.snap_to(app.player.x, app.player.y)


def _build_open_world(app):
    add_wall(app, 0, 0, config.WORLD_WIDTH, 40)
    add_wall(app, 0, config.WORLD_HEIGHT - 40, config.WORLD_WIDTH, config.WORLD_HEIGHT)
    add_wall(app, 0, 0, 40, config.WORLD_HEIGHT)
    add_wall(
        app,
        config.WORLD_WIDTH - 40,
        0,
        config.WORLD_WIDTH,
        config.WORLD_HEIGHT,
    )

    rng = random.Random(42)
    for _ in range(14):
        cx = rng.uniform(150, config.WORLD_WIDTH - 150)
        cy = rng.uniform(150, config.WORLD_HEIGHT - 150)
        radius = rng.uniform(20, 60)
        sides = rng.choice((3, 4, 6))
        rotation = rng.uniform(0, 360)
        add_decoration(app, cx, cy, radius, sides, rotation, "#334b3d")

    app.player = Player(200, 700, app.state)
    app.interactables.append(
        {
            "x": 500,
            "y": 400,
            "label": "PNJ",
            "prompt": "E — Parler",
            "points": polygon_points(500, 400, 26, 3, -90),
            "color": config.COLOR_NPC,
            "handler": app.npc_talk,
        }
    )
    app.interactables.append(
        {
            "x": 800,
            "y": 300,
            "label": "FORGE",
            "prompt": "E — Forger",
            "points": polygon_points(800, 300, 26, 4),
            "color": config.COLOR_FORGE,
            "handler": app.use_forge,
        }
    )
    app.portals.append(
        {
            "x": config.WORLD_WIDTH - 150,
            "y": 700,
            "radius": 34,
            "target": "dungeon",
            "label": "DONJON",
        }
    )


def _build_dungeon(app):
    width = config.DUNGEON_WIDTH
    height = config.DUNGEON_HEIGHT
    add_wall(app, 0, 0, width, 40)
    add_wall(app, 0, height - 40, width, height)
    add_wall(app, 0, 0, 40, height)
    add_wall(app, width - 40, 0, width, height)
    add_wall(app, 400, 200, 460, 520)
    add_wall(app, 880, 520, 1200, 580)

    add_decoration(app, 1300, 280, 120, 6, 0, "#661a4d")

    app.player = Player(140, 500, app.state)
    app.portals.append(
        {"x": 110, "y": 120, "radius": 34, "target": "world", "label": "FUIR"}
    )

    app.enemies.append(Enemy(700, 300, max_hp=3, speed=120.0, shards_value=10))
    app.enemies.append(Enemy(900, 720, max_hp=4, speed=135.0, shards_value=12))
    app.enemies.append(Enemy(1150, 420, max_hp=4, speed=140.0, shards_value=12))
    app.enemies.append(
        Enemy(
            1250,
            800,
            max_hp=8,
            speed=165.0,
            shards_value=60,
            is_murderer=True,
            label="MEURTRIER",
        )
    )

    boss = Enemy(
        1380,
        220,
        max_hp=40,
        speed=95.0,
        shards_value=250,
        is_boss=True,
        label="BOSS — DÉTENTEUR DU TITRE",
    )
    app.enemies.append(boss)
    app.boss = boss
    app.boss_spawned = True
