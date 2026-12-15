"""Instances mUBQP à deux critères.

Le générateur est une TRADUCTION EN PYTHON du générateur officiel en R
`mubqpGenerator.R` d'Arnaud Liefooghe et Sébastien Verel, publié sur MOCObench :
    https://sourceforge.net/projects/mocobench/   (dossier trunk/mubqp/generator)
Nous avons repris le même algorithme :
- coefficients entiers dans [-100, 100] ;
- un tirage « zéro ou non » par case de la matrice (densité d), commun aux deux critères ;
- corrélation rho entre les deux critères, obtenue avec une loi normale à deux dimensions
  de matrice R = 2 sin(pi/6 * C) puis la fonction de répartition (copule gaussienne),
  ce qui donne une corrélation exactement rho entre les valeurs uniformes.
Seule différence : le générateur aléatoire de Python n'est pas celui de R, donc pour une
même graine les nombres ne sont pas identiques à ceux du script R.

Une instance est un couple de matrices (Q1, Q2). Pour x binaire :
    f_k(x) = x^T Q_k x, à MAXIMISER, sans contrainte.

Formats de fichier :
- `.npz` (notre format simplifié) : Q1, Q2 et les paramètres ;
- `.dat` (format officiel MOCObench) : lu par `charger_dat`, pour utiliser les
  instances officielles publiées.
Nom des fichiers, comme MOCObench : mubqp_{rho}_{M}_{N}_{d}_{graine}, avec M = 2 critères.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.stats import norm

BORNE_INF = -100
BORNE_SUP = 100
M = 2  # nombre de critères


@dataclass
class Instance:
    Q1: np.ndarray
    Q2: np.ndarray
    n: int
    d: float
    rho: float
    seed: int

    @property
    def nom(self) -> str:
        return f"mubqp_{float(self.rho)}_{M}_{self.n}_{float(self.d)}_{self.seed}"

    @property
    def matrices(self) -> tuple[np.ndarray, np.ndarray]:
        return self.Q1, self.Q2


def generer(n: int, d: float, rho: float, seed: int = 0) -> Instance:
    """Crée une instance mUBQP (traduction de mubqpGenerator.R)."""
    if not 0.0 < d <= 1.0:
        raise ValueError("la densité d doit être dans ]0, 1]")
    if not -1.0 < rho < 1.0:
        raise ValueError("la corrélation rho doit être dans ]-1, 1[")

    rng = np.random.default_rng(seed)

    # Matrice de corrélation C, puis correction R = 2 sin(pi/6 C) (comme dans le script R).
    C = np.array([[1.0, rho], [rho, 1.0]])
    R = 2.0 * np.sin(np.pi / 6.0 * C)

    nb_cases = n * n
    zero = rng.random(nb_cases)                                   # runif(1) par case
    fim = norm.cdf(rng.multivariate_normal([0.0, 0.0], R, size=nb_cases))
    valeurs = np.rint(BORNE_INF + (BORNE_SUP - BORNE_INF) * fim).astype(np.int64)
    valeurs[zero >= d] = 0                                        # densité

    # Le script R écrit les cases dans l'ordre c(1,1) ... c(N,1) c(1,2) ... (par colonne).
    Q1 = valeurs[:, 0].reshape(n, n, order="F")
    Q2 = valeurs[:, 1].reshape(n, n, order="F")
    return Instance(Q1=Q1, Q2=Q2, n=n, d=float(d), rho=float(rho), seed=seed)


# --------------------------------------------------------------------------- .npz

def sauvegarder(instance: Instance, dossier: str | Path) -> Path:
    dossier = Path(dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    chemin = dossier / f"{instance.nom}.npz"
    np.savez_compressed(
        chemin, Q1=instance.Q1, Q2=instance.Q2,
        n=instance.n, d=instance.d, rho=instance.rho, seed=instance.seed,
    )
    return chemin


def charger(chemin: str | Path) -> Instance:
    """Charge une instance .npz (notre format) ou .dat (format officiel)."""
    chemin = Path(chemin)
    if chemin.suffix == ".dat":
        return charger_dat(chemin)
    data = np.load(chemin)
    return Instance(
        Q1=data["Q1"], Q2=data["Q2"], n=int(data["n"]),
        d=float(data["d"]), rho=float(data["rho"]), seed=int(data["seed"]),
    )


# --------------------------------------------------------------------------- .dat

def charger_dat(chemin: str | Path, seed: int = -1) -> Instance:
    """Lit une instance au format officiel MOCObench (.dat).

    Format : lignes « c ... » (commentaires), puis « p MUBQP rho M N d »,
    puis « p matrices », puis N*N lignes contenant M entiers (un par critère).
    La graine n'est pas écrite dans le fichier : on la reprend du nom si possible.
    """
    chemin = Path(chemin)
    with open(chemin, encoding="utf-8") as f:
        lignes = iter(f)
        ligne = next(lignes)
        while ligne.startswith("c"):
            ligne = next(lignes)
        morceaux = ligne.split()
        if morceaux[:2] != ["p", "MUBQP"]:
            raise ValueError(f"ligne « p MUBQP » attendue dans {chemin}")
        rho, m, n, d = float(morceaux[2]), int(morceaux[3]), int(morceaux[4]), float(morceaux[5])
        if m != M:
            raise ValueError(f"{chemin} a {m} critères, ce projet n'en traite que {M}")
        if next(lignes).split() != ["p", "matrices"]:
            raise ValueError(f"ligne « p matrices » attendue dans {chemin}")
        valeurs = np.loadtxt(lignes, dtype=np.int64, ndmin=2)
    if valeurs.shape != (n * n, M):
        raise ValueError(f"{chemin} : {valeurs.shape[0]} lignes lues, {n * n} attendues")

    if seed < 0:
        try:
            seed = int(chemin.stem.split("_")[-1])
        except ValueError:
            seed = -1
    # x^T Q x ne change pas si on transpose Q : l'ordre de lecture n'a pas d'effet
    # sur les valeurs des critères. On suit l'ordre du script R (par colonne).
    Q1 = valeurs[:, 0].reshape(n, n, order="F")
    Q2 = valeurs[:, 1].reshape(n, n, order="F")
    return Instance(Q1=Q1, Q2=Q2, n=n, d=d, rho=rho, seed=seed)


def sauvegarder_dat(instance: Instance, chemin: str | Path) -> Path:
    """Écrit une instance au format officiel .dat (pour échanger avec d'autres outils)."""
    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    valeurs = np.column_stack([instance.Q1.ravel(order="F"), instance.Q2.ravel(order="F")])
    with open(chemin, "w", encoding="utf-8") as f:
        f.write(f"c file generated by pareto_q (Python port of mubqpGenerator.R) with seed {instance.seed}\n")
        f.write("c version 1.0\nc\nc one column for each dimension\n")
        f.write("c each matrix is given by: c(1,1) ... c(N,1) c(1,2) ... c(N,2) ... c(N,N)\nc\n")
        f.write(f"p MUBQP {instance.rho} {M} {instance.n} {instance.d}\np matrices\n")
        np.savetxt(f, valeurs, fmt="%d", delimiter="  ")
    return chemin
