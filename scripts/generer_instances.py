"""Génère le jeu d'instances commun à toute l'équipe.

Générateur : traduction Python du générateur officiel mubqpGenerator.R
(Liefooghe et Verel, MOCObench), voir pareto_q/instances.py.

On garde un jeu volontairement réduit (le cœur du projet est de tester les solveurs) :
- 4 petites instances (n = 18) avec leur front exact : d = 0.8 et rho = -0.5 / 0 / 0.5,
  plus une instance d = 0.4, rho = 0 pour voir l'effet de la densité.
  n = 18 fait partie des tailles du script officiel produceAllInstances.py.
- 1 instance moyenne (n = 128, d = 0.8, rho = 0), taille du script officiel.
- 1 grande instance : l'instance officielle n = 1000 (d = 0.8, rho = 0) et son front
  de référence
  -> python scripts/telecharger_instances_officielles.py

Les graines sont fixes : tout le monde obtient exactement les mêmes instances.

Usage : python scripts/generer_instances.py
"""

import sys
import time
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

from pareto_q import front_exact, generer, sauvegarder  # noqa: E402

PETITES = [(18, 0.8, rho) for rho in (-0.5, 0.0, 0.5)] + [(18, 0.4, 0.0)]   # (n, d, rho)
MOYENNES = [(128, 0.8, 0.0)]
GRAINE = 0


def main():
    dossier_fronts = RACINE / "instances" / "fronts_exacts"
    dossier_fronts.mkdir(parents=True, exist_ok=True)

    for n, d, rho in PETITES:
        inst = generer(n, d, rho, seed=GRAINE)
        sauvegarder(inst, RACINE / "instances" / "petites")
        t = time.perf_counter()
        X, F = front_exact(inst.Q1, inst.Q2)
        np.savez_compressed(dossier_fronts / f"{inst.nom}_front.npz", X=X, F=F)
        print(f"{inst.nom:28s} front exact : {len(F):3d} points "
              f"({time.perf_counter() - t:.1f} s)")

    for n, d, rho in MOYENNES:
        inst = generer(n, d, rho, seed=GRAINE)
        sauvegarder(inst, RACINE / "instances" / "moyennes")
        print(f"{inst.nom:28s} générée")


if __name__ == "__main__":
    main()
