"""Point d'entrée du jeu."""

import tkinter as tk

from geometria.app import App


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
