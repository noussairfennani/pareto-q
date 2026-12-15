# Règles de travail

## Git

1. Toujours partir d'un `main` à jour :
   ```bash
   git checkout main
   git pull
   git checkout -b solveurs-classiques     # une branche par tâche
   ```
2. Faire des commits petits, avec un message clair en français
   (ex. `Ajout du recuit simulé dwave-samplers`).
3. Pousser la branche : `git push -u origin solveurs-classiques`.
4. Ouvrir une **Pull Request** sur GitHub. Un autre membre relit, puis on fusionne.
5. **Jamais de push direct sur `main`.**

Avant de pousser : `python -m pytest` doit passer.

Noms de branches de la semaine 1 :

| Membre | Branche |
|---|---|
| Noussair | `socle` (déjà fusionné) |
| Ahlam | `solveurs-classiques` |
| Aya | `solveurs-quantiques` |
| Walid | `rapports` (rapports de la semaine dans `rapports/`) |

## Ajouter un solveur

Copier `pareto_q/solveurs/modele_solveur.py` et suivre les étapes écrites en haut du fichier.
Tous les solveurs passent par la classe `Solveur` : même mesure du temps, même calcul de l'énergie,
même compteur d'appels.

## Comparaisons équitables

- Mêmes instances (celles de `instances/`, graines fixes).
- Même solveur, mêmes réglages, même nombre d'appels pour toutes les méthodes comparées.
- Plusieurs graines par test (au moins 10), puis un test statistique.
- Hypervolume toujours calculé avec `bornes_instance` sur le front exact (petites instances)
  ou le front de référence (grandes instances).

## Résultats

- Tableaux : `resultats/tableaux/` (CSV).
- Figures : `resultats/figures/` (PNG).
- Chaque fichier de résultats doit pouvoir être recréé par un script de `scripts/`.
