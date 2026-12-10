# GEOMETRIA — UNE VIE

Prototype vertical slice (Godot 4) du concept RPG / Open World / PvP / Donjons à direction
artistique géométrique (inspirée de Geometry Dash).

> **Principe fondamental : UNE VIE. AUCUN DROIT À L'ERREUR.**

## Lancer le projet

1. Installer [Godot 4.2+](https://godotengine.org/download) (version standard, pas .NET).
2. Ouvrir Godot → *Import* → sélectionner `project.godot`.
3. Lancer avec **F5**.

## Contrôles

| Action | Touche |
|---|---|
| Se déplacer | ZQSD / WASD / Flèches |
| Attaquer | Espace ou Clic gauche |
| Interagir (PNJ, Forge) | E |

## Contenu de la vertical slice

- **Personnage géométrique** (carré) : ATQ, DEF (chance de parade), éclats (monnaie),
  vies supplémentaires.
- **Monde ouvert** : zone sûre sans combat, PNJ (quête), Forge (améliorations), portail vers le donjon.
- **Donjon** : ennemis IA, un **meurtrier** (rouge, identifiable), **boss** détenteur du titre,
  portail pour fuir à tout moment.
- **Système de meurtriers** : le meurtrier est visible en rouge ; l'éliminer octroie une vie
  supplémentaire (récupérer un point de vie).
- **Boss final** : le vaincre confère le **titre** (base du système de succession du niveau 120).
- **Mort permanente (simulée)** : un seul point de vie ; tout coup non paré est mortel sauf si
  une vie supplémentaire est disponible. La mort supprime la progression et affiche l'écran de
  « nouvelle vie — 10 € (simulé) ». Aucun paiement réel n'est implémenté.

## Correspondance concept → prototype

| Système du document de conception | État dans la vertical slice |
|---|---|
| 01 — Personnage (ATQ/DEF/PV/équipement/améliorations) | ATQ/DEF/éclats + Forge (les armes détaillées viendront ensuite) |
| 02 — Vie (1 PV, mort définitive, nouvelle partie payante, vie récupérée sur meurtrier) | Implémenté, paiement simulé |
| 03 — Monde ouvert sans combat | Implémenté (exploration, quête PNJ, forge) |
| 04 — Donjons (120 niveaux, boss, PvP, portails) | 1 donjon jouable avec boss + portail de fuite ; le PvP multi-joueurs est hors périmètre de la slice |
| 05 — Meurtriers (identification, traque, vie récupérée) | Meurtrier IA rouge dans le donjon ; traque multi-joueurs à venir |
| 06 — Boss final (joueur réel, succession, IA relais) | Boss IA confère le titre ; succession entre joueurs réels à venir (serveur) |
| 07 — Économie (jeu 80 €, nouvelle partie 10 €) | Simulé à l'écran ; intégration paiements à venir |

## Architecture

```
project.godot            Configuration, autoloads (GameState, Hud), entrées
scenes/                  Scènes (menu, monde ouvert, donjon, mort, joueur, ennemi, HUD)
scripts/game_state.gd    État global, sauvegarde JSON (user://savegame.json), règles de vie
scripts/player.gd        Déplacement, attaque en arc, parade, mort permanente
scripts/enemy.gd         IA de poursuite, contact mortel, butin, signaux
scripts/level_builder.gd Utilitaires de construction de niveaux (murs, portails, spawns)
scripts/interactable.gd  Points d'interaction (PNJ, Forge)
scripts/open_world.gd    Zone sûre : PNJ, forge, portail donjon
scripts/dungeon.gd       Donjon : vagues, meurtrier, boss, victoire
```

## Feuille de route (prochaines étapes)

1. 120 donjons générés par palier de difficulté (données de boss par niveau).
2. Multijoueur (serveur autoritaire) : PvP limité aux donjons, traque des meurtriers,
   succession du boss final (joueur réel + IA de relais).
3. Armes et équipements avec inventaire.
4. Intégration paiement réelle (nouvelle vie 10 €) et achat du jeu.
