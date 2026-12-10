"""Utilitaires de collision."""

WALL_EPSILON = 0.01


def rects_overlap(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


def slide(x, y, half_w, half_h, dx, dy, walls):
    if dx:
        x += dx
        box = (x - half_w, y - half_h, x + half_w, y + half_h)
        for wall in walls:
            if rects_overlap(box, (wall.x1, wall.y1, wall.x2, wall.y2)):
                if dx > 0:
                    x = wall.x1 - half_w - WALL_EPSILON
                else:
                    x = wall.x2 + half_w + WALL_EPSILON
                box = (x - half_w, y - half_h, x + half_w, y + half_h)
    if dy:
        y += dy
        box = (x - half_w, y - half_h, x + half_w, y + half_h)
        for wall in walls:
            if rects_overlap(box, (wall.x1, wall.y1, wall.x2, wall.y2)):
                if dy > 0:
                    y = wall.y1 - half_h - WALL_EPSILON
                else:
                    y = wall.y2 + half_h + WALL_EPSILON
                box = (x - half_w, y - half_h, x + half_w, y + half_h)
    return x, y
