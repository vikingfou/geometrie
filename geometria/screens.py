"""Écrans de menu et de mort permanente."""

import tkinter as tk

from . import config

TITLE_FONT = ("Helvetica", 46, "bold")
SUB_FONT = ("Helvetica", 18)
TEXT_FONT = ("Helvetica", 16)
BTN_FONT = ("Helvetica", 14, "bold")


def _add_button(app, x, y, text, command):
    def run():
        app.root.focus_set()
        command()

    button = tk.Button(
        app.root,
        text=text,
        command=run,
        font=BTN_FONT,
        bg="#2a2d3a",
        fg="#ffffff",
        activebackground="#3a3e50",
        activeforeground="#ffffff",
        relief=tk.FLAT,
        padx=18,
        pady=8,
        cursor="hand2",
    )
    app.canvas.create_window(x, y, window=button)
    app.widgets.append(button)


def build_menu(app):
    canvas = app.canvas
    width = config.WINDOW_WIDTH
    canvas.create_rectangle(0, 0, width, config.WINDOW_HEIGHT, fill="#12121a", outline="")
    canvas.create_polygon(
        140, 620, 220, 620, 180, 540, fill="#232633", outline=""
    )
    canvas.create_rectangle(1000, 520, 1090, 610, fill="#232633", outline="")
    canvas.create_polygon(
        1120, 200, 1180, 260, 1120, 320, 1060, 260, fill="#2a2438", outline=""
    )
    canvas.create_text(
        width / 2, 180, text="GEOMETRIA — UNE VIE", fill=config.COLOR_PLAYER, font=TITLE_FONT
    )
    canvas.create_text(
        width / 2,
        250,
        text="Une seule vie. Aucun droit à l'erreur.",
        fill="#c9cdd8",
        font=SUB_FONT,
    )
    if app.state.has_save():
        _add_button(app, width / 2, 390, "CONTINUER", app.enter_world)
        _add_button(app, width / 2, 460, "NOUVELLE VIE — 10 € (simulé)", app.new_run)
    else:
        _add_button(app, width / 2, 420, "NOUVELLE VIE — 10 € (simulé)", app.new_run)


def build_death(app):
    canvas = app.canvas
    width = config.WINDOW_WIDTH
    canvas.create_rectangle(0, 0, width, config.WINDOW_HEIGHT, fill="#1f0808", outline="")
    canvas.create_polygon(
        200, 600, 280, 600, 240, 520, fill="#33131c", outline=""
    )
    canvas.create_rectangle(980, 500, 1070, 590, fill="#33131c", outline="")
    canvas.create_text(
        width / 2, 160, text="PERSONNAGE SUPPRIMÉ", fill="#ff5555", font=TITLE_FONT
    )
    canvas.create_text(
        width / 2,
        260,
        text="Vies consommées : %d\n"
        "Le paiement d'une nouvelle vie (10 €) est simulé dans ce prototype."
        % (app.state.run_count + 1),
        fill="#d9c2c2",
        font=TEXT_FONT,
        justify="center",
    )
    _add_button(app, width / 2, 420, "NOUVELLE VIE — 10 € (simulé)", app.new_run)
