"""Premiers résultats de la semaine 1 : ce que trouve une grille de poids fixe.

Pour chaque instance :
- « grille exacte » : pour 11 poids w = 0, 0.1, ..., 1, on prend le MEILLEUR point possible
  de la somme pondérée (calculé à partir du front exact). C'est le mieux qu'une grille
  de 11 poids puisse faire, même avec un solveur parfait.
- « descente » : la même grille, mais avec notre solveur de base (descente locale),
  répétée sur 10 graines.

Sortie : resultats/tableaux/semaine1.csv

Usage : python scripts/resultats_semaine1.py
"""

import csv
import sys
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

from pareto_q import (bornes_instance, charger, evaluer_objectifs,  # noqa: E402
                      hypervolume_normalise, nb_compromis, somme_ponderee)
from pareto_q.solveurs import DescenteLocale  # noqa: E402

POIDS = np.linspace(0, 1, 11)
GRAINES = range(10)


def grille_descente(inst, num_reads, graine):
    solveur = DescenteLocale(num_reads=num_reads)
    points, temps = [], 0.0
    for w in POIDS:
        res = solveur.resoudre(somme_ponderee(inst.Q1, inst.Q2, w), seed=graine)
        points.append(evaluer_objectifs(inst.Q1, inst.Q2, res.meilleure))
        temps += res.temps
    return np.vstack(points), solveur.nb_appels, temps


def main():
    lignes = []
    instances = sorted((RACINE / "instances" / "petites").glob("*.npz"))
    officielle = RACINE / "instances" / "officielles" / "mubqp_0.0_2_1000_0.8_0.npz"
    if officielle.exists():
        instances.append(officielle)
    else:
        print("(instance officielle absente : lancer telecharger_instances_officielles.py)")

    for chemin in instances:
        inst = charger(chemin)
        if inst.n <= 25:
            F_ref = np.load(RACINE / "instances" / "fronts_exacts" / f"{inst.nom}_front.npz")["F"]
            type_ref, num_reads = "front exact", 20
        else:
            F_ref = np.load(chemin.with_name(f"{inst.nom}_reference.npz"))["F"]
            type_ref, num_reads = "front de référence officiel", 3
        ideal, ref = bornes_instance(F_ref)
        hv_ref = hypervolume_normalise(F_ref, ideal, ref)

        # Grille exacte (meilleur cas pour 11 poids).
        idx = {int(np.argmax(w * F_ref[:, 0] + (1 - w) * F_ref[:, 1])) for w in POIDS}
        F_grille = F_ref[sorted(idx)]

        # Grille avec la descente locale, plusieurs graines.
        graines = GRAINES if inst.n <= 25 else range(3)
        hv, nb, tps = [], [], []
        for g in graines:
            F, appels, temps = grille_descente(inst, num_reads, g)
            hv.append(hypervolume_normalise(F, ideal, ref))
            nb.append(nb_compromis(F))
            tps.append(temps)

        ligne = {
            "instance": inst.nom, "n": inst.n, "d": inst.d, "rho": inst.rho,
            "reference": type_ref,
            "compromis_reference": len(F_ref),
            "hv_reference": round(hv_ref, 4),
            "compromis_grille_exacte": len(F_grille),
            "hv_grille_exacte": round(hypervolume_normalise(F_grille, ideal, ref), 4),
            "compromis_descente_moy": round(float(np.mean(nb)), 1),
            "hv_descente_moy": round(float(np.mean(hv)), 4),
            "hv_descente_ecart_type": round(float(np.std(hv)), 4),
            "appels": appels,
            "temps_s_moy": round(float(np.mean(tps)), 3),
            "graines": len(graines),
        }
        lignes.append(ligne)
        print(ligne)

    sortie = RACINE / "resultats" / "tableaux" / "semaine1.csv"
    sortie.parent.mkdir(parents=True, exist_ok=True)
    with open(sortie, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0]))
        w.writeheader()
        w.writerows(lignes)
    print(f"\nTableau : {sortie}")


if __name__ == "__main__":
    main()
