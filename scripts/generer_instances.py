"""Génère le jeu d'instances commun à toute l'équipe.

- Petites instances (n <= 20) : on calcule aussi leur front exact.
- Grandes instances (n = 100 à 1000) : front exact impossible, on comparera
  à un front de référence (meilleurs points trouvés toutes méthodes confondues).

Les graines sont fixes : tout le monde obtient exactement les mêmes instances.
Les grandes instances ne sont pas mises sur Git (trop lourdes) : chacun lance
ce script chez soi.

Usage : python scripts/generer_instances.py [--sans-grandes]
"""

import argparse
import sys
import time
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

from pareto_q import front_exact, generer, sauvegarder  # noqa: E402

DENSITES = [0.2, 0.8]
CORRELATIONS = [-0.5, 0.0, 0.5]
PETITES_TAILLES = [10, 15, 20]
GRANDES_TAILLES = [100, 500, 1000]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sans-grandes", action="store_true")
    args = parser.parse_args()

    dossier_petites = RACINE / "instances" / "petites"
    dossier_fronts = RACINE / "instances" / "fronts_exacts"
    dossier_fronts.mkdir(parents=True, exist_ok=True)

    for n in PETITES_TAILLES:
        for d in DENSITES:
            for rho in CORRELATIONS:
                inst = generer(n, d, rho, seed=1)
                sauvegarder(inst, dossier_petites)
                t = time.perf_counter()
                X, F = front_exact(inst.Q1, inst.Q2)
                np.savez_compressed(dossier_fronts / f"{inst.nom}_front.npz", X=X, F=F)
                print(f"{inst.nom:32s} front exact : {len(F):3d} points "
                      f"({time.perf_counter() - t:.1f} s)")

    if not args.sans_grandes:
        for n in GRANDES_TAILLES:
            for d in DENSITES:
                for rho in CORRELATIONS:
                    inst = generer(n, d, rho, seed=1)
                    sauvegarder(inst, RACINE / "instances" / "grandes")
                    print(f"{inst.nom:32s} générée")


if __name__ == "__main__":
    main()
