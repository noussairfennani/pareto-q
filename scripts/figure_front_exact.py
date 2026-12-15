"""Figure : front exact d'une petite instance + solutions supportées.

Montre aussi le point clé du projet : une grille de sommes pondérées ne
trouve que les points « supportés » (sur l'enveloppe convexe), alors que le
front exact en contient d'autres.

Usage : python scripts/figure_front_exact.py [nom_instance]
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

from pareto_q import (bornes_instance, charger, evaluer_objectifs,  # noqa: E402
                      hypervolume_normalise, non_domines)

NOM = sys.argv[1] if len(sys.argv) > 1 else "mubqp_0.0_2_18_0.8_0"


def main():
    inst = charger(RACINE / "instances" / "petites" / f"{NOM}.npz")
    front = np.load(RACINE / "instances" / "fronts_exacts" / f"{NOM}_front.npz")
    X, F = front["X"], front["F"]

    # Points trouvés par une somme pondérée exacte, pour 11 poids : on prend
    # le meilleur point du front exact pour chaque poids.
    poids = np.linspace(0, 1, 11)
    idx = {int(np.argmax(w * F[:, 0] + (1 - w) * F[:, 1])) for w in poids}
    F_somme = F[sorted(idx)]

    ideal, ref = bornes_instance(F)
    hv_exact = hypervolume_normalise(F, ideal, ref)
    hv_somme = hypervolume_normalise(F_somme, ideal, ref)

    fig, ax = plt.subplots(figsize=(6, 4.5))
    ordre = np.argsort(F[:, 0])
    ax.step(F[ordre, 0], F[ordre, 1], where="post", color="0.7", lw=1)
    ax.scatter(F[:, 0], F[:, 1], s=22, color="#2a6fdb",
               label=f"Front exact ({len(F)} points, HV={hv_exact:.3f})")
    ax.scatter(F_somme[:, 0], F_somme[:, 1], s=80, facecolors="none",
               edgecolors="#d1495b", lw=1.6,
               label=f"Somme pondérée, 11 poids ({len(F_somme)} points, HV={hv_somme:.3f})")
    ax.scatter(*ref, marker="x", color="k", label="Point de référence")
    ax.set_xlabel("$f_1$ (à maximiser)")
    ax.set_ylabel("$f_2$ (à maximiser)")
    ax.set_title(f"Instance {NOM}")
    ax.legend(fontsize=8, loc="upper right")
    ax.grid(alpha=0.3)
    fig.tight_layout()

    sortie = RACINE / "resultats" / "figures" / f"front_exact_{NOM}.png"
    sortie.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(sortie, dpi=200)
    print(f"Figure : {sortie}")
    print(f"Front exact : {len(F)} points | somme pondérée : {len(F_somme)} points")

    # Vérification : les valeurs stockées correspondent bien aux solutions.
    assert np.array_equal(evaluer_objectifs(inst.Q1, inst.Q2, X), F)
    assert len(non_domines(F)) == len(F)


if __name__ == "__main__":
    main()
