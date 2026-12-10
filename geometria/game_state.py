"""État global du joueur et persistance."""

import json

from . import config


class GameState:
    def __init__(self):
        self.spare_lives = 0
        self.attack = 10
        self.defense = 0
        self.shards = 0
        self.is_murderer = False
        self.has_title = False
        self.dungeon_kills = 0
        self.quest_done = False
        self.run_count = 0
        self.load()

    @property
    def block_chance(self):
        return min(0.05 * self.defense, 0.6)

    def has_save(self):
        try:
            with open(config.SAVE_PATH, "r", encoding="utf-8"):
                return True
        except OSError:
            return False

    def gain_shards(self, amount):
        self.shards += amount

    def buy_upgrade(self):
        if self.shards < config.UPGRADE_COST:
            return False
        self.shards -= config.UPGRADE_COST
        self.attack += 3
        self.defense += 1
        self.save()
        return True

    def gain_spare_life(self):
        self.spare_lives += 1

    def consume_spare_life(self):
        if self.spare_lives > 0:
            self.spare_lives -= 1
            return True
        return False

    def become_murderer(self):
        self.is_murderer = True

    def register_kill(self, is_boss):
        self.dungeon_kills += 1
        quest_completed = False
        if is_boss:
            self.has_title = True
        if not self.quest_done and self.dungeon_kills >= config.QUEST_TARGET:
            self.quest_done = True
            self.shards += config.QUEST_REWARD
            quest_completed = True
        return quest_completed

    def reset_run(self):
        self.spare_lives = 0
        self.attack = 10
        self.defense = 0
        self.shards = 0
        self.is_murderer = False
        self.has_title = False
        self.dungeon_kills = 0
        self.quest_done = False
        self.run_count += 1
        self.save()

    def save(self):
        data = {
            "spare_lives": self.spare_lives,
            "attack": self.attack,
            "defense": self.defense,
            "shards": self.shards,
            "is_murderer": self.is_murderer,
            "has_title": self.has_title,
            "dungeon_kills": self.dungeon_kills,
            "quest_done": self.quest_done,
            "run_count": self.run_count,
        }
        with open(config.SAVE_PATH, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)

    def load(self):
        try:
            with open(config.SAVE_PATH, "r", encoding="utf-8") as file:
                data = json.load(file)
        except (OSError, ValueError):
            return
        if not isinstance(data, dict):
            return
        self.spare_lives = int(data.get("spare_lives", 0))
        self.attack = int(data.get("attack", 10))
        self.defense = int(data.get("defense", 0))
        self.shards = int(data.get("shards", 0))
        self.is_murderer = bool(data.get("is_murderer", False))
        self.has_title = bool(data.get("has_title", False))
        self.dungeon_kills = int(data.get("dungeon_kills", 0))
        self.quest_done = bool(data.get("quest_done", False))
        self.run_count = int(data.get("run_count", 0))
