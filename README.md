<p align="center">
  <img src="docs/title.png" alt="R4YQUADS, a custom menu for Nintendo DS Lite" width="100%">
</p>

Un menu pour DS Lite aux couleurs de Rayquaza, lancé automatiquement par une cartouche **DSpico**. Une jaquette à la fois, en grand, deux flèches, et c'est tout.

<p align="center">
  <img src="docs/demo.gif" alt="Défilement des jeux Pokémon dans le menu" width="340">
</p>

## Les Pokémon

<p align="center">
  <img src="docs/pokemon.png" alt="Diamond, Pearl, Platinum, HeartGold, SoulSilver, Black, White, Black 2, White 2" width="100%">
</p>

| Région | Versions |
| --- | --- |
| Sinnoh | Diamond, Pearl, Platinum |
| Johto | HeartGold, SoulSilver |
| Unys | Black, White, Black 2, White 2 |

Aucun jeu n'est fourni. Chacun ajoute les copies de ses propres cartouches dans le dossier `Jeux/`.

## À l'écran

| Accueil | Réglages | Thème shiny | Quitter |
| :---: | :---: | :---: | :---: |
| <img src="docs/home.png" width="200"> | <img src="docs/settings.png" width="200"> | <img src="docs/shiny.png" width="200"> | <img src="docs/quit.png" width="200"> |

- Écran du haut animé : Rayquaza flotte, les rayons tournent.
- Deux thèmes, vert et shiny, changeables depuis les réglages.
- Un jeu sans jaquette affiche le nom de son fichier.

## Commandes

| Bouton | Action |
| --- | --- |
| Gauche, droite, ou les flèches à l'écran | Changer de jeu |
| A | Lancer le jeu |
| L | Retour, puis proposition de quitter |
| R | Réglages |

## Installer sur la cartouche

1. Construire l'archive avec `./test/run.sh` : elle arrive dans `release/carte-r4yquads.zip`.
2. Décompresser son contenu à la racine d'une microSD en FAT32.
3. Copier ses jeux dans `Jeux/`.
4. Jaquettes (facultatif) : `_pico/covers/user/<nom du fichier>.nds.bmp`, image 128×96 en 256 couleurs, dessin dans le coin haut gauche sur 106×96.

## Développer

Il faut Docker et [uv](https://docs.astral.sh/uv/).

```bash
git clone --recurse-submodules <url du dépôt>
docker compose -f emu/compose.yml up -d --build   # émulateur sur 127.0.0.1:6080
./test/run.sh                                     # thèmes, compilation, archive, vérification à l'écran
```

| Dossier | Contenu |
| --- | --- |
| `pico-launcher/` | Le menu (C++), version modifiée de Pico Launcher |
| `design/` | Les scripts qui génèrent les deux thèmes |
| `emu/` | melonDS dans Docker, affiché dans le navigateur |
| `test/` | Démarre l'archive dans l'émulateur et compare l'écran |
| `base/` | La version officielle pour DSpico, base de l'archive |

## État

Le menu fonctionne dans l'émulateur melonDS. **Il n'a pas encore été essayé sur une vraie DS**, et le lancement d'un jeu n'a pas pu y être vérifié. Toutes les images de cette page viennent de l'émulateur, avec des entrées de démonstration à la place des jeux.

## Crédits et droits

- Basé sur [Pico Launcher](https://github.com/LNH-team/pico-launcher) (commit `b087565`) de la LNH team, licence zlib. La version présente ici est modifiée.
- Pokémon, Rayquaza et les jaquettes appartiennent à Nintendo, Game Freak et The Pokémon Company. Jaquettes : [GameTDB](https://www.gametdb.com).
- Projet personnel, sans lien avec ces sociétés. Les droits de l'image de départ (`design/source.jpg`) n'ont pas été vérifiés : retirer les visuels Pokémon avant toute diffusion publique.
