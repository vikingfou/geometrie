# GEOMETRIA — UNE VIE

Prototype vertical slice en **Python / pygame** du concept RPG / Open World / PvP / Donjons
à direction artistique géométrique (inspirée de Geometry Dash).

> **Principe fondamental : UNE VIE. AUCUN DROIT À L'ERREUR.**

## Lancer le jeu

Prérequis : **Python 3.8+** et **pygame 2.5+**.

```bash
pip install -r requirements.txt
python3 main.py
```

## Contrôles

| Action | Touche |
|---|---|
| Se déplacer | ZQSD / WASD / Flèches |
| Attaquer | Espace ou Clic gauche |
| Interagir (PNJ, Forge) | E |
| Retour au menu | Échap |

## Caméra

La caméra suit le joueur en continu avec un lissage (interpolation) et reste bornée aux
limites du monde : plus de déplacement « fenêtre fixe », l'exploration est fluide dans les
grandes zones. Les constantes se règlent dans `geometria/config.py`
(`CAMERA_SMOOTHING`, tailles du monde et du donjon).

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
    config.py              Constantes : fenêtre, mondes, caméra, équilibrage, couleurs
    game_state.py          État global, quête, forge, mort permanente, sauvegarde JSON
    physics.py             Collisions AABB et glissement le long des murs
    entities.py            Joueur (déplacement, attaque en arc, parade) et ennemis (IA, boss, meurtrier)
    worlds.py              Construction des niveaux : monde ouvert, donjon, portails, PNJ
    camera.py              Caméra suiveuse : lissage et bornes du monde
    app.py                 Boucle de jeu pygame : entrées, mise à jour, rendu, HUD
    screens.py             Écrans : menu principal et mort permanente
tests/
    test_logic.py          Tests headless (SDL dummy) : état, physique, caméra, portails, boss, mort
```

## Lancer les tests

```bash
python3 -m unittest tests.test_logic -v
```

Les tests tournent sans écran (driver SDL `dummy`) et couvrent la caméra suiveuse,
les changements de scène par portail, le meurtrier, le boss, la mort permanente
et les collisions.

## Feuille de route (prochaines étapes)

1. 120 donjons générés par palier de difficulté (données de boss par niveau).
2. Multijoueur (serveur autoritaire) : PvP limité aux donjons, traque des meurtriers,
   succession du boss final (joueur réel + IA de relais).
3. Armes et équipements avec inventaire.
4. Intégration paiement réelle (nouvelle vie 10 €) et achat du jeu.
