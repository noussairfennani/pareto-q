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
python -m pytest                # tout doit passer
python scripts/generer_instances.py   # recrée aussi les grandes instances
```

## Organisation du code

```
pareto_q/
  instances.py      générateur mUBQP (n, densité d, corrélation rho, graine)
  probleme.py       évaluation de f1, f2 ; somme pondérée ; format dictionnaire
  pareto.py         dominance, filtrage, front exact par énumération (n <= 25)
  hypervolume.py    hypervolume 2D, point de référence, normalisation
  solveurs/
    base.py         interface commune Solveur (compte les appels, mesure le temps)
    simples.py      solveur aléatoire et descente locale (références de base)
    modele_solveur.py   modèle à copier pour ajouter un solveur
scripts/            génération des instances, figures, exemples
instances/
  petites/          n = 10, 15, 20 (dans Git)
  fronts_exacts/    front exact de chaque petite instance (dans Git)
  grandes/          n = 100, 500, 1000 (PAS dans Git : à régénérer)
resultats/          tableaux et figures produits par les expériences
tests/              tests automatiques (pytest)
```

## Utilisation rapide

```python
from pareto_q import charger, somme_ponderee, evaluer_objectifs, bornes_instance, hypervolume_normalise
from pareto_q.solveurs import DescenteLocale
import numpy as np

inst = charger("instances/petites/mubqp_n20_d0.8_r0_s1.npz")
front = np.load("instances/fronts_exacts/mubqp_n20_d0.8_r0_s1_front.npz")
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

| | Tailles `n` | Densités `d` | Corrélations `rho` | Graine |
|---|---|---|---|---|
| Petites (front exact connu) | 10, 15, 20 | 0.2, 0.8 | -0.5, 0, 0.5 | 1 |
| Grandes (front de référence) | 100, 500, 1000 | 0.2, 0.8 | -0.5, 0, 0.5 | 1 |

Nom d'un fichier : `mubqp_n{n}_d{d}_r{rho}_s{graine}.npz`.

## Règles de travail

Voir [CONTRIBUTING.md](CONTRIBUTING.md).
