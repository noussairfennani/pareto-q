"""Reproductibilité du SQA (réglage de référence) sur l'instance officielle MOCObench n = 1000.

Deux appels avec la même graine (0), pour Q1 et Q2 : les solutions sont-elles identiques ?
Usage : python scripts/verifier_sqa_officielle.py
Sortie : resultats/tableaux/sqa_reproductibilite_officielle.csv
"""

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"

import csv  # noqa: E402
import platform  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

from pareto_q import charger  # noqa: E402
from pareto_q.solveurs import RecuitQuantiqueSimule  # noqa: E402


def main():
    inst = charger(RACINE / "instances" / "officielles" / "mubqp_0.0_2_1000_0.8_0.npz")
    s = RecuitQuantiqueSimule(num_reads=100, num_sweeps=125, trotter=8, num_threads=1)
    s.resoudre(-np.eye(4), seed=0)   # premier appel non mesuré
    lignes = []
    for k, Q in enumerate(inst.matrices):
        a, b = s.resoudre(-Q, seed=0), s.resoudre(-Q, seed=0)
        lignes.append({"instance": inst.nom, "machine": f"{platform.system()} {platform.machine()}",
                       "critere": f"Q{k + 1}", "graine": 0, "num_reads": 100,
                       "identiques": bool(np.array_equal(a.X, b.X)),
                       "meilleure_valeur": -float(a.energies.min()),
                       "temps_s": round((a.temps + b.temps) / 2, 3)})
        print(lignes[-1], flush=True)
    sortie = RACINE / "resultats" / "tableaux" / "sqa_reproductibilite_officielle.csv"
    with open(sortie, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0]))
        w.writeheader()
        w.writerows(lignes)


if __name__ == "__main__":
    main()
