"""Mesures du tabou sur l'instance officielle MOCObench n = 1000, et comparaison au front.

Trois résultats cités dans l'état d'avancement, qui n'avaient pas leur fichier :
  1. tabou timeout = 5 ms (10 graines, Q1 et Q2) ;
  2. tabou num_restarts = 0, timeout très grand (5 graines, Q1 et Q2), avec un second
     appel de la graine 0 pour vérifier que les solutions sont identiques ;
  3. meilleures valeurs trouvées comparées aux maxima du front de référence MOCObench.

Prérequis : python scripts/telecharger_instances_officielles.py
Usage : python scripts/verifier_tabou_officielle.py
Sorties : resultats/tableaux/tabou_officielle.csv et resultats/tableaux/front_mocobench.csv
"""

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"

import csv  # noqa: E402
import json  # noqa: E402
import platform  # noqa: E402
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

from pareto_q import charger  # noqa: E402
from pareto_q.solveurs import RechercheTabou  # noqa: E402

OFFICIELLES = RACINE / "instances" / "officielles"
TABLEAUX = RACINE / "resultats" / "tableaux"
MACHINE = f"{platform.system()} {platform.machine()}"


def ecrire(lignes, nom):
    TABLEAUX.mkdir(parents=True, exist_ok=True)
    with open(TABLEAUX / nom, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0]))
        w.writeheader()
        w.writerows(lignes)


def main():
    inst = charger(OFFICIELLES / "mubqp_0.0_2_1000_0.8_0.npz")
    with np.load(OFFICIELLES / "mubqp_0.0_2_1000_0.8_0_reference.npz") as f:
        front = f["F"]
    references = front.max(axis=0)

    essais = ([({"timeout": 5}, g) for g in range(10)]
              + [({"num_restarts": 0, "timeout": 600000}, g) for g in range(5)]
              + [({"num_restarts": 0, "timeout": 600000}, 0)])   # second appel, graine 0
    lignes, premiers, meilleures = [], {}, [-np.inf, -np.inf]
    for k, Q in enumerate(inst.matrices):
        for reglages, g in essais:
            s = RechercheTabou(num_reads=100, **reglages)
            if not lignes:
                s.resoudre(-np.eye(4), seed=0)   # premier appel non mesuré
            r = s.resoudre(-Q, seed=g)
            valeurs = -r.energies
            cle = (k, json.dumps(reglages), g)
            identiques = ""
            if cle in premiers:
                identiques = bool(np.array_equal(premiers[cle], r.X))
            else:
                premiers[cle] = r.X
            meilleures[k] = max(meilleures[k], float(valeurs.max()))
            lignes.append({
                "instance": inst.nom, "machine": MACHINE, "critere": f"Q{k + 1}",
                "reglages": json.dumps(reglages), "graine": g, "num_reads": 100,
                "meilleure_valeur": float(valeurs.max()),
                "reference_mocobench": float(references[k]),
                "appel_reussi": bool(valeurs.max() >= references[k]),
                "lectures_reference": int((valeurs >= references[k]).sum()),
                "temps_s": round(r.temps, 3),
                "solutions_differentes": r.nb_differentes,
                "differentes_a_1pct": int(len(np.unique(
                    r.X[valeurs >= references[k] - 0.01 * abs(references[k])], axis=0))),
                "identique_au_premier_appel": identiques,
            })
            print(lignes[-1], flush=True)
            ecrire(lignes, "tabou_officielle.csv")

    ecrire([{"instance": inst.nom, "critere": f"Q{k + 1}", "points_du_front": len(front),
             "max_front_mocobench": float(references[k]),
             "meilleure_valeur_tabou": meilleures[k],
             "egal": meilleures[k] == float(references[k])} for k in range(2)],
           "front_mocobench.csv")


if __name__ == "__main__":
    main()
