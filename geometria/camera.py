"""Caméra suivant le joueur avec adoucissement et bornes du monde."""

from . import config


class Camera:
    def __init__(self, world_width, world_height):
        self.world_width = world_width
        self.world_height = world_height
        self.x = 0.0
        self.y = 0.0

    def _clamp(self, x, y):
        max_x = max(0.0, self.world_width - config.WINDOW_WIDTH)
        max_y = max(0.0, self.world_height - config.WINDOW_HEIGHT)
        return min(max(x, 0.0), max_x), min(max(y, 0.0), max_y)

    def snap_to(self, target_x, target_y):
        self.x, self.y = self._clamp(
            target_x - config.WINDOW_WIDTH / 2, target_y - config.WINDOW_HEIGHT / 2
        )

    def follow(self, target_x, target_y, dt):
        desired_x, desired_y = self._clamp(
            target_x - config.WINDOW_WIDTH / 2, target_y - config.WINDOW_HEIGHT / 2
        )
        smoothing = min(1.0, config.CAMERA_SMOOTHING * dt)
        self.x += (desired_x - self.x) * smoothing
        self.y += (desired_y - self.y) * smoothing

    def apply(self, x, y):
        return x - self.x, y - self.y
