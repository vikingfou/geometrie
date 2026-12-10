"""Écrans de menu et de mort permanente."""

import pygame

from . import config


class Button:
    def __init__(self, rect, text, command, font):
        self.rect = rect
        self.text = text
        self.command = command
        self.font = font


def _add_button(app, cx, cy, text, command):
    font = pygame.font.SysFont("helvetica", 18, bold=True)
    label = font.render(text, True, "#ffffff")
    rect = pygame.Rect(0, 0, label.get_width() + 36, label.get_height() + 16)
    rect.center = (int(cx), int(cy))
    app.buttons.append(Button(rect, text, command, font))


def _draw_background(surface, base, shape_color):
    surface.fill(base)
    pygame.draw.polygon(surface, shape_color, [(140, 620), (220, 620), (180, 540)])
    pygame.draw.rect(surface, shape_color, pygame.Rect(1000, 520, 90, 90))
    pygame.draw.polygon(
        surface, shape_color, [(1120, 200), (1180, 260), (1120, 320), (1060, 260)]
    )


def _draw_buttons(app):
    mouse_pos = pygame.mouse.get_pos()
    for button in app.buttons:
        color = "#3a3e50" if button.rect.collidepoint(mouse_pos) else "#2a2d3a"
        pygame.draw.rect(app.surface, color, button.rect, border_radius=6)
        label = button.font.render(button.text, True, "#ffffff")
        app.surface.blit(label, label.get_rect(center=button.rect.center))


def show_menu(app):
    app.screen = "menu"
    app.buttons = []
    if app.state.has_save():
        _add_button(app, config.WINDOW_WIDTH / 2, 390, "CONTINUER", app.enter_world)
        _add_button(
            app,
            config.WINDOW_WIDTH / 2,
            460,
            "NOUVELLE VIE — 10 € (simulé)",
            app.new_run,
        )
    else:
        _add_button(
            app,
            config.WINDOW_WIDTH / 2,
            420,
            "NOUVELLE VIE — 10 € (simulé)",
            app.new_run,
        )


def draw_menu(app):
    surface = app.surface
    _draw_background(surface, "#12121a", "#232633")
    title = app.font_title.render("GEOMETRIA — UNE VIE", True, config.COLOR_PLAYER)
    surface.blit(title, title.get_rect(center=(config.WINDOW_WIDTH / 2, 180)))
    subtitle = app.font_subtitle.render(
        "Une seule vie. Aucun droit à l'erreur.", True, "#c9cdd8"
    )
    surface.blit(subtitle, subtitle.get_rect(center=(config.WINDOW_WIDTH / 2, 250)))
    _draw_buttons(app)


def show_death(app):
    app.screen = "death"
    app.buttons = []
    _add_button(
        app,
        config.WINDOW_WIDTH / 2,
        420,
        "NOUVELLE VIE — 10 € (simulé)",
        app.new_run,
    )


def draw_death(app):
    surface = app.surface
    _draw_background(surface, "#1f0808", "#33131c")
    title = app.font_title.render("PERSONNAGE SUPPRIMÉ", True, "#ff5555")
    surface.blit(title, title.get_rect(center=(config.WINDOW_WIDTH / 2, 160)))
    lines = (
        "Vies consommées : %d" % (app.state.run_count + 1),
        "Le paiement d'une nouvelle vie (10 €) est simulé dans ce prototype.",
    )
    y = 260
    for line in lines:
        label = app.font_text.render(line, True, "#d9c2c2")
        surface.blit(label, label.get_rect(center=(config.WINDOW_WIDTH / 2, y)))
        y += 34
    _draw_buttons(app)
