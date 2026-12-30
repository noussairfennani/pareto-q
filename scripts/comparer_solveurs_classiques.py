import csv
import sys
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

from pareto_q.instances import charger
from pareto_q.solveurs import (
    SolveurAleatoire,
    DescenteLocale,
    RecuitSimule,
    RechercheTabou
)


# Réglages provisoires, à fixer ensemble pour la comparaison des 6 solveurs.
# Tabou : timeout en ms par lecture. Le temps du tabou est imposé par ce
# réglage : 20 ms est le plus petit timeout testé qui atteint la meilleure valeur connue sur n = 1000.
NUM_SWEEPS_RECUIT = 1000
TIMEOUT_TABOU_MS = 20


def main():
    rapide = "--rapide" in sys.argv
    sans_1000 = "--sans-1000" in sys.argv
    num_reads = 10 if rapide else 100
    graines = range(1) if rapide else range(10)

    solveurs = [
        SolveurAleatoire(num_reads=num_reads),
        DescenteLocale(num_reads=num_reads),
        RecuitSimule(num_reads=num_reads, num_sweeps=NUM_SWEEPS_RECUIT),
        RechercheTabou(num_reads=num_reads, timeout=TIMEOUT_TABOU_MS)
    ]

    instances = sorted(
        (RACINE / "instances" / "petites").glob("*.npz")
    )
    instances += sorted(
        (RACINE / "instances" / "moyennes").glob("*.npz")
    )
    if not sans_1000 and not rapide:
        officielle = (RACINE / "instances" / "officielles"
                      / "mubqp_0.0_2_1000_0.8_0.npz")
        if officielle.exists():
            instances.append(officielle)
        else:
            print("Instance n=1000 absente : lancer "
                  "scripts/telecharger_instances_officielles.py")

    lignes = []

    for chemin in instances:
        inst = charger(chemin)

        # Recuperer les optima des petites instances
        optima = [None, None]

        if inst.n == 18:
            chemin_front = (
                RACINE / "instances" / "fronts_exacts"
                / f"{inst.nom}_front.npz"
            )

            with np.load(chemin_front) as front:
                optima = np.max(front["F"], axis=0)

        # Tester Q1 puis Q2 sans les combiner
        for k, Q in enumerate([inst.Q1, inst.Q2]):
            optimum = optima[k]

            for solveur in solveurs:
                for graine in graines:

                    # Maximiser Q revient a minimiser -Q
                    res = solveur.resoudre(-Q, seed=graine)

                    meilleure = -float(np.min(res.energies))

                    ecart = None
                    if optimum is not None:
                        ecart = float(optimum - meilleure)

                        if ecart < -1e-8:
                            raise ValueError("Optimum depasse")

                    lignes.append({
                        "instance": inst.nom,
                        "n": inst.n,
                        "critere": f"Q{k + 1}",
                        "solveur": solveur.nom,
                        "graine": graine,
                        "num_reads": num_reads,
                        "reglages": " ".join(
                            f"{c}={v}" for c, v in solveur.reglages.items()
                        ),
                        "meilleure_valeur": meilleure,
                        "optimum": optimum,
                        "ecart": ecart,
                        "temps_s": round(res.temps, 6),
                        "solutions_differentes": res.nb_differentes
                    })

                print(inst.nom, f"Q{k + 1}", solveur.nom, "OK")

    # Enregistrer les resultats
    nom_fichier = (
        "solveurs_classiques_test.csv" if rapide
        else "solveurs_classiques.csv"
    )

    sortie = RACINE / "resultats" / "tableaux" / nom_fichier
    sortie.parent.mkdir(parents=True, exist_ok=True)

    with open(sortie, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=list(lignes[0])
        )
        writer.writeheader()
        writer.writerows(lignes)

    print(f"\n{len(lignes)} experiences terminees")
    print(f"Resultats : {sortie}")


if __name__ == "__main__":
    main()