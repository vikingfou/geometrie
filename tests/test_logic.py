"""Tests de logique exécutables sans affichage (SDL dummy)."""

import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from geometria import config
from geometria.app import App
from geometria.entities import Enemy
from geometria.game_state import GameState
from geometria.physics import slide
from geometria.worlds import Wall


def _use_test_save():
    config.SAVE_PATH = "/tmp/geometria_test_save.json"
    if os.path.exists(config.SAVE_PATH):
        os.remove(config.SAVE_PATH)


class GameStateTest(unittest.TestCase):
    def setUp(self):
        _use_test_save()
        self.state = GameState()

    def test_defaults_and_save(self):
        self.assertEqual(self.state.attack, 10)
        self.assertEqual(self.state.spare_lives, 0)
        self.state.save()
        self.assertEqual(GameState().attack, 10)

    def test_reset_run(self):
        self.state.reset_run()
        self.assertEqual(self.state.run_count, 1)
        self.assertEqual(self.state.attack, 10)
        self.assertFalse(self.state.has_title)

    def test_upgrade(self):
        self.assertFalse(self.state.buy_upgrade())
        self.state.shards = config.UPGRADE_COST
        self.assertTrue(self.state.buy_upgrade())
        self.assertEqual((self.state.attack, self.state.defense, self.state.shards), (13, 1, 0))


class PhysicsTest(unittest.TestCase):
    def test_slide_blocks_on_x(self):
        wall = Wall(200, 0, 240, 400)
        x, _ = slide(180, 100, 18, 18, 50, 0, [wall])
        self.assertLessEqual(x, 182)

    def test_slide_blocks_on_y(self):
        top_wall = Wall(200, 0, 240, 40)
        _, y = slide(220, 100, 18, 18, 0, -100, [top_wall])
        self.assertGreaterEqual(y, 58)


class GameFlowTest(unittest.TestCase):
    def setUp(self):
        _use_test_save()
        self.app = App()
        self.state = self.app.state

    def test_menu_then_world(self):
        self.assertEqual(self.app.screen, "menu")
        self.app.enter_world()
        self.assertEqual(self.app.screen, "world")
        self.assertIsNotNone(self.app.player)

    def test_camera_follows_player(self):
        self.app.enter_world()
        self.app.player.x = config.WORLD_WIDTH - 200
        self.app.player.y = config.WORLD_HEIGHT - 200
        for _ in range(120):
            self.app.update_game(1 / 60)
        self.assertAlmostEqual(
            self.app.camera.x, config.WORLD_WIDTH - config.WINDOW_WIDTH, delta=2
        )
        self.assertAlmostEqual(
            self.app.camera.y, config.WORLD_HEIGHT - config.WINDOW_HEIGHT, delta=2
        )

    def test_camera_clamped_to_world(self):
        self.app.enter_world()
        for _ in range(60):
            self.app.update_game(1 / 60)
        self.assertGreaterEqual(self.app.camera.x, 0)
        self.assertGreaterEqual(self.app.camera.y, 0)
        self.assertLessEqual(self.app.camera.x, config.WORLD_WIDTH - config.WINDOW_WIDTH)
        self.assertLessEqual(self.app.camera.y, config.WORLD_HEIGHT - config.WINDOW_HEIGHT)

    def test_portal_switches_scene(self):
        self.app.enter_world()
        portal = self.app.portals[0]
        self.app.player.x, self.app.player.y = portal["x"], portal["y"]
        self.app.portal_cd = 0.0
        self.app.update_game(1 / 60)
        self.assertEqual(self.app.screen, "dungeon")

    def test_murderer_grants_spare_life(self):
        self.app.enter_dungeon()
        murderer = next(e for e in self.app.enemies if e.is_murderer)
        murderer.take_damage(999, self.app)
        self.assertEqual(self.state.spare_lives, 1)

    def test_boss_grants_title_and_victory(self):
        self.app.enter_dungeon()
        self.app.boss.take_damage(999, self.app)
        self.assertTrue(self.state.has_title)
        self.app.update_game(1 / 60)
        self.assertTrue(self.app.victory)
        self.assertIsNotNone(self.app.message)

    def test_death_goes_to_death_screen(self):
        self.app.enter_dungeon()
        self.state.defense = 0
        self.state.spare_lives = 0
        self.app.damage_player()
        self.assertEqual(self.app.screen, "death")

    def test_spare_life_absorbs_lethal_hit(self):
        self.app.enter_dungeon()
        self.state.defense = 0
        self.state.spare_lives = 1
        self.app.damage_player()
        self.assertEqual(self.app.screen, "dungeon")
        self.assertEqual(self.state.spare_lives, 0)
        self.assertGreater(self.app.player.invuln, 0)


if __name__ == "__main__":
    unittest.main()
