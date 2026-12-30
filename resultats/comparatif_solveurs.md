# Comparatif des 6 solveurs et guide de choix

Mono-critère (Q1 puis Q2 maximisés séparément), 100 lectures par appel, graines 0 à 9, un seul fil
d'exécution. Les réglages des quatre premiers solveurs sont ceux de `comparer_solveurs_classiques.py`.
Contrôle : sur les 400 essais communs, 399 redonnent exactement la meilleure valeur déjà publiée.

```bash
python scripts/comparer_solveurs.py communes          # idem : matrices, budget, taille, reproductibilite
python scripts/analyser_solveurs.py                   # synthèses, tests statistiques, figures
```

## Quel solveur choisir

| Situation | Solveur | Réglage | Mesure |
|---|---|---|---|
| n = 18 | Descente locale | 100 lectures | optimum dans 80 appels sur 80, en 6 ms |
| n = 128 | Tabou | `timeout=5` | 99 % des lectures à la meilleure valeur connue, 0,6 s |
| n = 1000, le plus rapide | Tabou | `timeout=20` | 29 % des lectures, 3,6 s |
| n = 1000, reproductible | Tabou | `num_restarts=0, timeout=600000` | 70 % des lectures, 9,8 s |
| n = 2000 | Tabou | `timeout=200` | meilleure valeur trouvée, 6 s (10 lectures) |
| n = 4000 | Tabou | `timeout=1000` | meilleure valeur trouvée, 28 s (10 lectures) |
| Beaucoup de bonnes solutions différentes (n = 1000) | Tabou | `timeout=5` | 89 solutions différentes à moins de 1 %, 2,1 s |
| Second avis, sans dépendre de l'horloge | SQA | `num_sweeps=125, trotter=8` | meilleure valeur connue dans tous les appels jusqu'à n = 1000 |

Les lignes n = 128 et n = 1000 portent sur Q1 seul (Q1 est le critère le plus difficile à n = 1000) ; le tableau
suivant fait la moyenne de Q1 et Q2.

La bifurcation simulée n'est pas retenue sur processeur. Elle reste à essayer sur carte graphique.

## Instances communes

« Lectures » : part des lectures qui atteignent l'optimum (n = 18) ou la meilleure valeur connue.
« Différentes » : solutions différentes à moins de 1 % de cette valeur, par appel.

| n | Solveur | Écart moyen (%) | Appels réussis (%) | Lectures (%) | Temps (s) | Différentes |
|---|---|---|---|---|---|---|
| 18 | Aléatoire | 41,5 | 0 | 0 | < 0,001 | 0 |
| 18 | Descente locale | 0 | 100 | 52,5 | 0,006 | 1 |
| 18 | Recuit simulé | 0 | 100 | 97,8 | 0,017 | 1 |
| 18 | Tabou (20 ms) | 0 | 100 | 99,9 | 2,10 | 1 |
| 18 | SQA | 0 | 100 | 100 | 0,063 | 1 |
| 18 | Bifurcation | 0 | 100 | 91,2 | 0,042 | 1 |
| 128 | Aléatoire | 76,3 | 0 | 0 | < 0,001 | 0 |
| 128 | Descente locale | 0,041 | 70 | 2,9 | 0,045 | 10,7 |
| 128 | Recuit simulé | 0 | 100 | 63,7 | 0,39 | 7,5 |
| 128 | Tabou (20 ms) | 0 | 100 | 100 | 2,12 | 1 |
| 128 | SQA | 0 | 100 | 78,5 | 0,45 | 3,5 |
| 128 | Bifurcation | 0 | 100 | 15,5 | 0,15 | 34,3 |
| 1000 | Aléatoire | 90,0 | 0 | 0 | < 0,001 | 0 |
| 1000 | Descente locale | 0,332 | 0 | 0 | 0,83 | 24,6 |
| 1000 | Recuit simulé | 0 | 100 | 20,0 | 27,1 | 41,7 |
| 1000 | Tabou (20 ms) | 0 | 100 | 50,5 | 3,50 | 16,3 |
| 1000 | SQA | 0 | 100 | 27,9 | 10,9 | 31,3 |
| 1000 | Bifurcation | 0,134 | 0 | 0 | 5,10 | 98,8 |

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

## Qualité selon le temps accordé

![Écart selon le temps](figures/comparatif_budget.png)

- La bifurcation a besoin d'au moins 1 000 étapes : la bibliothèque augmente la « pression » de 0,001 par étape
  jusqu'à 1. À 100 étapes (réglage de la semaine 1), l'écart est de 17 % (n = 128) et 21 % (n = 1000).
- Le temps du tabou vient de son `timeout`. À n = 4000, 20 ms par lecture ne suffisent plus : écart de 96 %.
- Limité par `timeout`, le tabou n'est pas reproductible à n = 1000 : même graine, solutions différentes.
  Avec `num_restarts=0` et un `timeout` très grand, il l'est.

## Taille et mémoire (10 lectures, densité 0,8, une graine)

| Solveur | n = 1000 | n = 2000 | n = 4000 | Mémoire à n = 4000 |
|---|---|---|---|---|
| Descente locale | 0,09 s | 0,3 s | 1,2 s | 1,5 Go |
| Recuit simulé | 4,4 s | 18 s | 72 s | 2,8 Go |
| Tabou | 1,2 s (20 ms) | 6,2 s (200 ms) | 28 s (1 000 ms) | 2,8 Go |
| SQA | 3,4 s | 13 s | 53 s | 3,8 Go |
| Bifurcation | 1,3 s | 5,0 s | 22 s | 1,5 Go |

Tous passent à n = 4000 ; la limite réelle n'a pas été atteinte. Installation : une commande `pip` par
bibliothèque. dwave-samplers (8 Mo) et OpenJij (2 Mo) sont légers ; simulated-bifurcation demande PyTorch
(1,1 Go, plus 3,5 Go de bibliothèques NVIDIA sous Linux).

## Limites

- **L'instance n = 1000 n'est pas l'officielle** : MOCObench n'était pas accessible depuis la machine de calcul.
  Elle est générée avec les mêmes paramètres (`mubqp_0.0_2_1000_0.8_1`). Après
  `python scripts/telecharger_instances_officielles.py`, le script prend l'officielle automatiquement.
- Pour n ≥ 64, la référence est la meilleure valeur trouvée, pas un optimum prouvé.
- Deux matrices par couple taille-densité. Les temps valent pour cette machine (ARM, un fil).
- Les petites instances rho = -0,5 et rho = 0,5 partagent une matrice (Q1 de l'une = Q2 de l'autre) :
  les 8 problèmes n = 18 n'en font que 7 différents.
- Les matrices de l'epsilon-contrainte (variables d'écart et pénalités) ne sont pas testées. Le classement
  peut changer.
