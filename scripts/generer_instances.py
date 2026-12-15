"""Génère le jeu d'instances commun à toute l'équipe.

Générateur : traduction Python du générateur officiel mubqpGenerator.R
(Liefooghe et Verel, MOCObench), voir pareto_q/instances.py.

- Petites instances (n = 10, 14, 18) : on calcule aussi leur front exact.
  n = 18 fait partie des tailles du script officiel produceAllInstances.py.
- Instances moyennes (n = 32, 64, 128) : mêmes tailles que le script officiel.
  Légères, elles sont mises sur Git. Pas de front exact : on comparera à un front de référence.
- Grandes instances (n = 1000, 2000) : on utilise directement les instances
  officielles publiées, avec leurs fronts de référence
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

CORRELATIONS = [-0.5, 0.0, 0.5]
DENSITES = [0.4, 0.8]
PETITES_TAILLES = [10, 14, 18]
MOYENNES_TAILLES = [32, 64, 128]
GRAINE = 0


def main():
    dossier_fronts = RACINE / "instances" / "fronts_exacts"
    dossier_fronts.mkdir(parents=True, exist_ok=True)

    for n in PETITES_TAILLES:
        for d in DENSITES:
            for rho in CORRELATIONS:
                inst = generer(n, d, rho, seed=GRAINE)
                sauvegarder(inst, RACINE / "instances" / "petites")
                t = time.perf_counter()
                X, F = front_exact(inst.Q1, inst.Q2)
                np.savez_compressed(dossier_fronts / f"{inst.nom}_front.npz", X=X, F=F)
                print(f"{inst.nom:28s} front exact : {len(F):3d} points "
                      f"({time.perf_counter() - t:.1f} s)")

    for n in MOYENNES_TAILLES:
        for d in DENSITES:
            for rho in CORRELATIONS:
                inst = generer(n, d, rho, seed=GRAINE)
                sauvegarder(inst, RACINE / "instances" / "moyennes")
                print(f"{inst.nom:28s} générée")


if __name__ == "__main__":
    main()
