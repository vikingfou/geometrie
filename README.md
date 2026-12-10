# GEOMETRIA — UNE VIE

Prototype vertical slice en **Python / tkinter** du concept RPG / Open World / PvP / Donjons
à direction artistique géométrique (inspirée de Geometry Dash).

> **Principe fondamental : UNE VIE. AUCUN DROIT À L'ERREUR.**

## Lancer le jeu

Prérequis : **Python 3.8+** avec tkinter (inclus avec Python sur Windows et macOS ;
sur Linux : `sudo apt install python3-tk`).

```bash
python3 main.py
```

## Contrôles

| Action | Touche |
|---|---|
| Se déplacer | ZQSD / WASD / Flèches |
| Attaquer | Espace ou Clic gauche |
| Interagir (PNJ, Forge) | E |

## Contenu de la vertical slice

- **Personnage géométrique** (carré bleu) : ATQ, DEF (chance de parade), éclats (monnaie),
  vies supplémentaires.
- **Monde ouvert** : zone sûre sans combat, PNJ (quête), Forge (améliorations), portail vers le donjon.
- **Donjon** : ennemis IA (triangles orange), un **meurtrier** (rouge, identifiable), **boss**
  détenteur du titre (hexagone), **portail pour fuir** à tout moment.
- **Système de meurtriers** : le meurtrier est visible en rouge ; l'éliminer octroie une vie
  supplémentaire (récupérer un point de vie).
- **Boss final** : le vaincre confère le **titre** (base du système de succession du niveau 120).
- **Mort permanente (simulée)** : un seul point de vie ; tout coup non paré est mortel sauf si
  une vie supplémentaire est disponible. La mort supprime la progression et affiche l'écran de
  « nouvelle vie — 10 € (simulé) ». Aucun paiement réel n'est implémenté.
- **Sauvegarde automatique** dans `savegame.json` à la racine du projet.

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
main.py                    Point d'entrée (python3 main.py)
geometria/
    config.py              Constantes : fenêtre, équilibrage, couleurs, sauvegarde
    game_state.py          État global, quête, forge, mort permanente, sauvegarde JSON
    physics.py             Collisions AABB et glissement le long des murs
    entities.py            Joueur (déplacement, attaque en arc, parade) et ennemis (IA, boss, meurtrier)
    worlds.py              Construction des niveaux : monde ouvert, donjon, portails, PNJ
    app.py                 Boucle de jeu tkinter : entrées, mise à jour, rendu, HUD
    screens.py             Écrans : menu principal et mort permanente
```

## Feuille de route (prochaines étapes)

1. 120 donjons générés par palier de difficulté (données de boss par niveau).
2. Multijoueur (serveur autoritaire) : PvP limité aux donjons, traque des meurtriers,
   succession du boss final (joueur réel + IA de relais).
3. Armes et équipements avec inventaire.
4. Intégration paiement réelle (nouvelle vie 10 €) et achat du jeu.
