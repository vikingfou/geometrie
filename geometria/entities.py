"""Entités du jeu : joueur et ennemis."""

import math

from . import config
from .physics import slide


class Player:
    def __init__(self, x, y, state):
        self.x = x
        self.y = y
        self.half = config.PLAYER_SIZE / 2
        self.state = state
        self.facing = (1.0, 0.0)
        self.cooldown = 0.0
        self.invuln = 0.0
        self.attack_fx_timer = 0.0

    def update(self, dt, app):
        dx = (1 if app.action_active("right") else 0) - (1 if app.action_active("left") else 0)
        dy = (1 if app.action_active("down") else 0) - (1 if app.action_active("up") else 0)
        length = math.hypot(dx, dy)
        if length:
            dx /= length
            dy /= length
            self.facing = (dx, dy)
        step = config.PLAYER_SPEED * dt
        self.x, self.y = slide(
            self.x, self.y, self.half, self.half, dx * step, dy * step, app.walls
        )
        self.cooldown = max(0.0, self.cooldown - dt)
        self.invuln = max(0.0, self.invuln - dt)
        self.attack_fx_timer = max(0.0, self.attack_fx_timer - dt)

    def try_attack(self, app):
        if self.cooldown > 0:
            return
        self.cooldown = config.ATTACK_COOLDOWN
        self.attack_fx_timer = 0.15
        for enemy in list(app.enemies):
            to_x = enemy.x - self.x
            to_y = enemy.y - self.y
            dist = math.hypot(to_x, to_y)
            if dist > config.ATTACK_RANGE or dist < 1e-6:
                continue
            dot = (to_x * self.facing[0] + to_y * self.facing[1]) / dist
            angle = math.degrees(math.acos(max(-1.0, min(1.0, dot))))
            if angle > config.ATTACK_ARC_DEG:
                continue
            enemy.take_damage(app.state.attack, app)


class Enemy:
    def __init__(
        self,
        x,
        y,
        max_hp=3,
        speed=120.0,
        shards_value=10,
        is_murderer=False,
        is_boss=False,
        label="",
    ):
        self.x = x
        self.y = y
        self.max_hp = max_hp
        self.hp = max_hp
        self.speed = speed
        self.shards_value = shards_value
        self.is_murderer = is_murderer
        self.is_boss = is_boss
        self.label = label
        self.radius = config.BOSS_RADIUS if is_boss else config.ENEMY_RADIUS
        self.hit_cooldown = 0.0
        self.flash = 0.0
        if is_murderer:
            self.color = config.COLOR_MURDERER
        elif is_boss:
            self.color = config.COLOR_BOSS
        else:
            self.color = config.COLOR_ENEMY

    def update(self, dt, app):
        self.hit_cooldown = max(0.0, self.hit_cooldown - dt)
        self.flash = max(0.0, self.flash - dt)
        player = app.player
        to_x = player.x - self.x
        to_y = player.y - self.y
        dist = math.hypot(to_x, to_y)
        if dist > 24.0:
            step = self.speed * dt
            self.x, self.y = slide(
                self.x,
                self.y,
                self.radius,
                self.radius,
                to_x / dist * step,
                to_y / dist * step,
                app.walls,
            )
        if dist < self.radius + config.ENEMY_CONTACT_DISTANCE and self.hit_cooldown <= 0.0:
            self.hit_cooldown = 1.0
            app.damage_player()

    def take_damage(self, amount, app):
        self.hp -= amount
        if self.hp <= 0:
            self.die(app)
        else:
            self.flash = 0.15

    def die(self, app):
        state = app.state
        state.gain_shards(self.shards_value)
        app.add_floater(self.x, self.y - 30, "+%d éclats" % self.shards_value, "#ffcc66")
        if self.is_murderer:
            state.gain_spare_life()
            app.add_floater(self.x, self.y - 58, "VIE RÉCUPÉRÉE", "#ff8855")
        if state.register_kill(self.is_boss):
            app.show_message(
                "Quête accomplie ! +%d éclats" % config.QUEST_REWARD
            )
        state.save()
        if self in app.enemies:
            app.enemies.remove(self)
