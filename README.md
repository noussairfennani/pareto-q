# PARETO-Q

Optimisation multi-objectif avec des solveurs QUBO : étude comparative des solveurs et des
méthodes de scalarisation sur le **mUBQP** à deux critères.

Projet PIC, EIL Côte d'Opale, Ingénieur 3e année Informatique, parcours IA.
Équipe : Noussair Fennani, Ahlam Nouri, Aya Bounoua, Walid Wankida. Encadrant : Arnaud Liefooghe.

## Le problème

Une instance est un couple de matrices `(Q1, Q2)`. Pour un vecteur binaire `x` :

- `f1(x) = xᵀ Q1 x` et `f2(x) = xᵀ Q2 x`, **à maximiser** ;
- pas de contrainte : tout `x` est valide.

Un solveur QUBO ne traite qu'un critère et **minimise**. On l'appelle donc plusieurs fois sur
`-(w·Q1 + (1-w)·Q2)` (scalarisation) pour construire le front de Pareto.

## Installation

```bash
git clone https://github.com/noussairfennani/pareto-q.git
cd pareto-q
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/Mac : source .venv/bin/activate)
pip install -r requirements.txt
pip install -r requirements-bifurcation.txt   # facultatif : bifurcation simulée (PyTorch, ~800 Mo)
python -m pytest                # tout doit passer
python scripts/telecharger_instances_officielles.py   # grande instance officielle (~8 Mo)
```

## Organisation du code

```
pareto_q/
  instances.py      générateur mUBQP (traduction du générateur officiel en R), lecture du format .dat
  probleme.py       évaluation de f1, f2 ; somme pondérée ; format dictionnaire
  pareto.py         dominance, filtrage, front exact par énumération (n <= 25)
  hypervolume.py    hypervolume 2D, point de référence, normalisation
  solveurs/
    base.py         interface commune Solveur (compte les appels, mesure le temps)
    simples.py      solveur aléatoire et descente locale (références de base)
    openjij_sqa.py  recuit quantique simulé (OpenJij)
    bifurcation.py  bifurcation simulée (simulated-bifurcation, PyTorch)
    modele_solveur.py   modèle à copier pour ajouter un solveur
scripts/            génération des instances, figures, exemples
instances/
  petites/          4 instances n = 18 (dans Git)
  fronts_exacts/    front exact de chaque petite instance (dans Git)
  moyennes/         1 instance n = 128 (dans Git)
  officielles/      1 instance officielle n = 1000 + front de référence (PAS dans Git : à télécharger)
notebooks/          essais de la semaine 1 (Colab)
resultats/          tableaux et figures produits par les expériences
tests/              tests automatiques (pytest)
```

## Utilisation rapide

```python
from pareto_q import charger, somme_ponderee, evaluer_objectifs, bornes_instance, hypervolume_normalise
from pareto_q.solveurs import DescenteLocale
import numpy as np

inst = charger("instances/petites/mubqp_0.0_2_18_0.8_0.npz")
front = np.load("instances/fronts_exacts/mubqp_0.0_2_18_0.8_0_front.npz")
ideal, ref = bornes_instance(front["F"])          # une fois par instance

solveur = DescenteLocale(num_reads=20)
points = []
for w in np.linspace(0, 1, 11):
    res = solveur.resoudre(somme_ponderee(inst.Q1, inst.Q2, w), seed=0)
    points.append(evaluer_objectifs(inst.Q1, inst.Q2, res.meilleure))
F = np.vstack(points)

print("appels :", solveur.nb_appels)
print("hypervolume :", hypervolume_normalise(F, ideal, ref))
```

## Jeu d'instances

**Origine.** Les instances suivent le benchmark mUBQP de Liefooghe, Verel et Hao, publié sur
[MOCObench](https://sourceforge.net/projects/mocobench/) (dossier `trunk/mubqp`).

- Le générateur officiel est écrit en R (`mubqpGenerator.R`). Nous l'avons **traduit en Python**
  (`pareto_q/instances.py`) en gardant le même algorithme : coefficients entiers dans [-100, 100],
  densité `d`, corrélation `rho` via une copule gaussienne de matrice `2 sin(pi/6 · rho)`.
  Le générateur aléatoire de Python n'étant pas celui de R, les nombres tirés diffèrent de ceux du
  script R pour une même graine, mais leur loi est la même.
- Les grandes instances sont les **instances officielles** publiées, avec les **fronts de référence**
  du dossier `set/2014_09_LVPH`. Le format officiel `.dat` est lu par `charger_dat`.
- Notre format de travail est un `.npz` simple (`Q1`, `Q2` et les paramètres).

Le jeu est volontairement réduit : le cœur du projet est de tester les solveurs et les méthodes.
Il fait tout de même varier la taille, la densité et la corrélation, comme prévu au cahier des charges.

| Instance | `n` | `d` | `rho` | Origine | Référence pour la qualité |
|---|---|---|---|---|---|
| `mubqp_-0.5_2_18_0.8_0` | 18 | 0.8 | -0.5 | générateur traduit | front exact |
| `mubqp_0.0_2_18_0.8_0` | 18 | 0.8 | 0 | générateur traduit | front exact |
| `mubqp_0.5_2_18_0.8_0` | 18 | 0.8 | 0.5 | générateur traduit | front exact |
| `mubqp_0.0_2_18_0.4_0` | 18 | 0.4 | 0 | générateur traduit | front exact |
| `mubqp_0.0_2_128_0.8_0` | 128 | 0.8 | 0 | générateur traduit | front de référence à construire |
| `mubqp_0.0_2_1000_0.8_0` | 1000 | 0.8 | 0 | officielle MOCObench | front de référence officiel |

Nom d'un fichier, comme sur MOCObench : `mubqp_{rho}_{M}_{n}_{d}_{graine}`, avec `M = 2` critères.

## Règles de travail

Voir [CONTRIBUTING.md](CONTRIBUTING.md).
