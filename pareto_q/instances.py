"""Génération et lecture des instances mUBQP à deux critères.

Une instance est un couple de matrices (Q1, Q2) de taille n x n.
Chaque critère vaut f_k(x) = x^T Q_k x, avec x un vecteur binaire, et on MAXIMISE.
Le problème est sans contrainte : tout vecteur x est une solution valide.

Paramètres (comme le benchmark mUBQP de Liefooghe, Verel et Hao) :
- n     : nombre de variables ;
- d     : densité, part des coefficients non nuls ;
- rho   : corrélation entre les coefficients des deux matrices (-1 à 1) ;
- seed  : graine, pour que tout le monde régénère exactement la même instance.

Les coefficients non nuls sont des entiers dans [-100, 100]. La corrélation est
obtenue avec une loi normale à deux dimensions ramenée sur cet intervalle.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.stats import norm

VALEUR_MAX = 100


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
        return f"mubqp_n{self.n}_d{self.d:g}_r{self.rho:g}_s{self.seed}"

    @property
    def matrices(self) -> tuple[np.ndarray, np.ndarray]:
        return self.Q1, self.Q2


def generer(n: int, d: float, rho: float, seed: int = 0) -> Instance:
    """Crée une instance mUBQP aléatoire reproductible."""
    if not 0.0 < d <= 1.0:
        raise ValueError("la densité d doit être dans ]0, 1]")
    if not -1.0 <= rho <= 1.0:
        raise ValueError("la corrélation rho doit être dans [-1, 1]")

    rng = np.random.default_rng(seed)
    # Couples (z1, z2) de loi normale avec corrélation rho.
    cov = np.array([[1.0, rho], [rho, 1.0]])
    z = rng.multivariate_normal([0.0, 0.0], cov, size=(n, n), method="cholesky")
    # Ramener sur [-100, 100] en entiers.
    u = norm.cdf(z)
    valeurs = np.rint(u * (2 * VALEUR_MAX) - VALEUR_MAX).astype(np.int64)

    # Même motif de zéros pour les deux matrices.
    masque = rng.random((n, n)) < d
    Q1 = np.where(masque, valeurs[..., 0], 0)
    Q2 = np.where(masque, valeurs[..., 1], 0)
    return Instance(Q1=Q1, Q2=Q2, n=n, d=d, rho=rho, seed=seed)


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
    data = np.load(chemin)
    return Instance(
        Q1=data["Q1"], Q2=data["Q2"], n=int(data["n"]),
        d=float(data["d"]), rho=float(data["rho"]), seed=int(data["seed"]),
    )
