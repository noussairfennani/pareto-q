"""Exemple d'utilisation de l'interface commune (modèle pour Ahlam et Aya).

On scalarise une instance avec w = 0.5, on appelle un solveur, et on affiche :
qualité, temps, nombre de solutions différentes, nombre d'appels.

Usage : python scripts/exemple_solveur.py
"""

import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

from pareto_q import evaluer_objectifs, generer, somme_ponderee  # noqa: E402
from pareto_q.solveurs import DescenteLocale, SolveurAleatoire  # noqa: E402


def main():
    inst = generer(n=100, d=0.8, rho=0.0, seed=1)
    Q = somme_ponderee(inst.Q1, inst.Q2, w=0.5)

    print(f"{'solveur':12s} {'meilleure énergie':>18s} {'temps (s)':>10s} "
          f"{'différentes':>12s} {'appels':>7s}")
    for solveur in [SolveurAleatoire(num_reads=50), DescenteLocale(num_reads=50)]:
        res = solveur.resoudre(Q, seed=0)
        print(f"{solveur.nom:12s} {res.energies.min():18.1f} {res.temps:10.3f} "
              f"{res.nb_differentes:12d} {solveur.nb_appels:7d}")

    f1, f2 = evaluer_objectifs(inst.Q1, inst.Q2, res.meilleure)[0]
    print(f"\nMeilleure solution de la descente : f1 = {f1}, f2 = {f2}")


if __name__ == "__main__":
    main()
