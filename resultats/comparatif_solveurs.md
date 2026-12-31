# Comparatif des 6 solveurs et guide de choix

Mono-critère (Q1 puis Q2 maximisés séparément), 100 lectures par appel, graines 0 à 9, un seul fil
d'exécution. Les réglages des quatre premiers solveurs sont ceux de `comparer_solveurs_classiques.py`.
Contrôle : sur les 400 essais communs, 399 redonnent exactement la meilleure valeur déjà publiée.

**Deux machines.** Les expériences *communes* (tableau « Instances communes », instance officielle MOCObench
n = 1000) ont été mesurées sur un PC de l'équipe (Windows 11, processeur x86, un fil). Les expériences
*matrices*, *budget* et *taille* ont été mesurées sur une autre machine (processeur ARM, un fil), et pour
n = 1000 sur une instance générée (`mubqp_0.0_2_1000_0.8_1`). Les temps des deux machines ne se comparent
pas directement. C'est surtout important pour le tabou, dont le réglage est un temps par lecture.

```bash
python scripts/comparer_solveurs.py communes          # idem : matrices, budget, taille, reproductibilite
python scripts/analyser_solveurs.py                   # synthèses, tests statistiques, figures
```

## Quel solveur choisir

| Situation | Solveur | Réglage | Mesure |
|---|---|---|---|
| n = 18 | Descente locale | 100 lectures | optimum dans 80 appels sur 80, en 10 ms |
| n = 128 | Tabou | `timeout=5` | 99 % des lectures à la meilleure valeur connue, 0,6 s (machine ARM) |
| n = 1000, le plus rapide | Tabou | `timeout=20` | référence atteinte dans 20 appels sur 20, 6,5 s (officielle) |
| Étude des méthodes de scalarisation (n ≤ 1000) | SQA | `num_sweeps=125, trotter=8` | 20 appels sur 20, reproductible, 44 bonnes solutions différentes, 14 à 41 s (officielle) |
| Vérification, reproductible | Tabou | `num_restarts=0, timeout=600000` | 10 appels sur 10, 91 % (Q1) et 21 % (Q2) des lectures, 2 à 5 bonnes solutions différentes, 16 à 30 s (officielle, 5 graines) |
| n = 2000 | Tabou | `timeout=200` | meilleure valeur trouvée, 6 s (10 lectures, machine ARM) |
| n = 4000 | Tabou | `timeout=1000` | meilleure valeur trouvée, 28 s (10 lectures, machine ARM) |
| Beaucoup de bonnes solutions différentes (n = 1000) | Tabou | `timeout=20` | 70 solutions différentes à moins de 1 %, 6,5 s (officielle) |

Choix proposé pour l'étude des méthodes : le SQA, et le tabou reproductible en vérification. Les deux sont
reproductibles et atteignent la référence à chaque appel sur l'officielle, en des temps proches ; le SQA renvoie
environ 10 fois plus de bonnes solutions différentes (utile pour l'archive). À valider avec l'encadrant.
Reproductibilité du SQA sur l'officielle : `tableaux/sqa_reproductibilite_officielle.csv`.

Attention : sur le PC de l'équipe, `timeout=5` n'atteint la référence de l'instance officielle n = 1000 que dans
5 appels sur 20 (3 pour Q1, 2 pour Q2 ; 2 sur 20 lors d'un premier essai), alors qu'il suffisait sur l'instance générée avec la machine ARM. L'instance
officielle est plus difficile (avec le même nombre de passages, les lectures réussies tombent de 20 % à 3,6 %
pour le recuit et de 28 % à 6,7 % pour le SQA) et la machine plus lente. Le `timeout` du tabou est donc à régler
selon l'instance et la machine ; `num_restarts=0` évite ce problème, au prix d'un temps plus long.
Mesures : `tableaux/tabou_officielle.csv` (`scripts/verifier_tabou_officielle.py`).

La bifurcation simulée n'est pas retenue sur processeur. Elle reste à essayer sur carte graphique.

## Instances communes

« Lectures » : part des lectures qui atteignent l'optimum (n = 18) ou la meilleure valeur connue.
« Différentes » : solutions différentes à moins de 1 % de cette valeur, par appel.

| n | Solveur | Écart moyen (%) | Appels réussis (%) | Lectures (%) | Temps (s) | Différentes |
|---|---|---|---|---|---|---|
| 18 | Aléatoire | 41,5 | 0 | 0 | < 0,001 | 0 |
| 18 | Descente locale | 0 | 100 | 52,5 | 0,010 | 1 |
| 18 | Recuit simulé | 0,039 | 99 | 96,8 | 0,022 | 1 |
| 18 | Tabou (20 ms) | 0 | 100 | 99,8 | 2,10 | 1 |
| 18 | SQA | 0 | 100 | 100 | 0,084 | 1 |
| 18 | Bifurcation | 0 | 100 | 91,2 | 0,046 | 1 |
| 128 | Aléatoire | 76,3 | 0 | 0 | < 0,001 | 0 |
| 128 | Descente locale | 0,041 | 70 | 2,9 | 0,069 | 10,7 |
| 128 | Recuit simulé | 0 | 100 | 64,2 | 0,52 | 7,1 |
| 128 | Tabou (20 ms) | 0 | 100 | 100 | 2,13 | 1,1 |
| 128 | SQA | 0 | 100 | 78,5 | 0,67 | 3,5 |
| 128 | Bifurcation | 0 | 100 | 15,6 | 0,16 | 34,4 |
| 1000 | Aléatoire | 91,8 | 0 | 0 | 0,004 | 0 |
| 1000 | Descente locale | 0,330 | 0 | 0 | 3,57 | 25,3 |
| 1000 | Recuit simulé | 0,0015 | 90 | 3,6 | 52,7 | 61,7 |
| 1000 | Tabou (20 ms) | 0 | 100 | 11,2 | 6,55 | 70,3 |
| 1000 | SQA | 0 | 100 | 6,7 | 25,6 | 44,2 |
| 1000 | Bifurcation | 0,177 | 0 | 0 | 9,98 | 98,7 |

n = 1000 : instance officielle MOCObench `mubqp_0.0_2_1000_0.8_0`. Les meilleures valeurs trouvées
(697 823 pour Q1, 678 017 pour Q2) sont exactement les maxima du front de référence MOCObench.
Mesures sur le PC de l'équipe (Windows 11, x86, un fil).

## Effet du type de matrice

![Temps pour réussir](figures/comparatif_matrices.png)

- **Taille** : c'est le facteur décisif. Avec ces réglages, le SQA est le plus efficace pour n = 64 et 128,
  le tabou à partir de n = 256.
- **Densité** : elle ne change pas le premier du classement, mais elle change les temps. À n = 512, passer de
  d = 0,8 à d = 0,1 divise le temps du recuit simulé par 5 et celui du SQA par 2. La bifurcation, la descente
  et le tabou n'y gagnent presque rien.
- **Corrélation** : elle n'intervient pas quand on optimise un seul critère. Sur la somme pondérée w = 0,5
  (n = 256, une matrice par valeur), le tabou et le SQA restent devant.

Tests sur 24 matrices (Friedman puis Wilcoxon apparié, correction de Holm) : pas de différence de meilleure
valeur entre tabou, SQA et recuit simulé ; tous trois font mieux que la bifurcation (p = 0,026) et que la
descente (p = 0,002). Sur la qualité moyenne des lectures : tabou, puis SQA, recuit, bifurcation, descente
(toutes les paires : p < 0,0001).

## Qualité selon le temps accordé (machine ARM, instance générée pour n = 1000)

![Écart selon le temps](figures/comparatif_budget.png)

- La bifurcation a besoin d'au moins 1 000 étapes : la bibliothèque augmente la « pression » de 0,001 par étape
  jusqu'à 1. À 100 étapes (réglage de la semaine 1), l'écart est de 17 % (n = 128) et 21 % (n = 1000).
- Le temps du tabou vient de son `timeout`. À n = 4000, 20 ms par lecture ne suffisent plus : écart de 96 %.
- Limité par `timeout`, le tabou n'est pas reproductible à n = 1000 : même graine, solutions différentes.
  Avec `num_restarts=0` et un `timeout` très grand, il l'est.

## Taille et mémoire (10 lectures, densité 0,8, une graine, machine ARM)

| Solveur | n = 1000 | n = 2000 | n = 4000 | Mémoire à n = 4000 |
|---|---|---|---|---|
| Descente locale | 0,09 s | 0,3 s | 1,2 s | 1,5 Go |
| Recuit simulé | 4,4 s | 18 s | 72 s | 2,8 Go |
| Tabou | 1,2 s (20 ms) | 6,2 s (200 ms) | 28 s (1 000 ms) | 2,8 Go |
| SQA | 3,4 s | 13 s | 53 s | 3,8 Go |
| Bifurcation | 1,3 s | 5,0 s | 22 s | 1,5 Go |

Tous passent à n = 4000 ; la limite réelle n'a pas été atteinte.

**Installation** (`pip install` dans un environnement Python 3.12 neuf, Windows 11) :

| Bibliothèque | Temps | Taille de l'environnement | Remarque |
|---|---|---|---|
| dwave-samplers 1.9.0 | 169 s | 103 Mo | aucun souci |
| openjij 0.13.0 | 226 s | 217 Mo | aucun souci |
| simulated-bifurcation 2.0.0 | 552 s | 801 Mo | installe PyTorch ; **échoue sous Windows si le chemin du dossier est trop long** (limite de 260 caractères) : environnement à placer dans un chemin court, ou chemins longs de Windows à activer |

Les paquets eux-mêmes sont petits (dwave-samplers 8 Mo, OpenJij 2 Mo) ; la taille vient surtout de numpy, scipy
et dimod. simulated-bifurcation est donc installé à part : `pip install -r requirements-bifurcation.txt`.

## Limites

- Les expériences *budget* et *taille* portent, pour n = 1000, sur une instance générée et ont été mesurées sur la
  machine ARM. Les expériences communes sont sur l'instance officielle et le PC de l'équipe.
- Les temps dépendent de la machine : sur la même instance (n = 128), le recuit et le SQA sont 1,3 à 1,5 fois
  plus lents sur le PC de l'équipe que sur la machine ARM ; le tabou limité en temps dure autant (2,1 s) mais
  cherche moins. À n = 1000, les deux machines n'ont pas mesuré la même instance : l'écart de temps du tabou
  (6,5 s contre 3,5 s à 20 ms ; 16 à 30 s contre 9,8 s avec `num_restarts=0`) mélange les deux effets.
- Pour n ≥ 64, la référence est la meilleure valeur trouvée, pas un optimum prouvé.
- Deux matrices par couple taille-densité. Les temps valent pour la machine de mesure indiquée.
- Les petites instances rho = -0,5 et rho = 0,5 partagent une matrice (Q1 de l'une = Q2 de l'autre) :
  les 8 problèmes n = 18 n'en font que 7 différents.
- Les matrices de l'epsilon-contrainte (variables d'écart et pénalités) ne sont pas testées. Le classement
  peut changer.
