"""Évaluation des solutions et scalarisation.

Convention à retenir :
- le mUBQP MAXIMISE f1 et f2 ;
- les solveurs QUBO MINIMISENT x^T Q x.
La fonction `somme_ponderee` renvoie donc la matrice à donner au solveur,
avec le signe déjà changé.
"""

from __future__ import annotations

import numpy as np


def evaluer(Q: np.ndarray, X: np.ndarray) -> np.ndarray:
    """Valeur x^T Q x pour une solution (vecteur) ou plusieurs (une par ligne)."""
    X = np.atleast_2d(X).astype(np.int64)
    return np.einsum("ij,jk,ik->i", X, Q, X)


def evaluer_objectifs(Q1: np.ndarray, Q2: np.ndarray, X: np.ndarray) -> np.ndarray:
    """Renvoie un tableau (nb_solutions, 2) avec (f1, f2) pour chaque solution."""
    return np.column_stack([evaluer(Q1, X), evaluer(Q2, X)])


def somme_ponderee(Q1: np.ndarray, Q2: np.ndarray, w: float) -> np.ndarray:
    """Matrice QUBO à minimiser pour maximiser w*f1 + (1-w)*f2.

    w est le poids du premier critère, entre 0 et 1.
    """
    if not 0.0 <= w <= 1.0:
        raise ValueError("le poids w doit être dans [0, 1]")
    return -(w * Q1 + (1.0 - w) * Q2).astype(float)


def vers_dictionnaire(Q: np.ndarray) -> dict[tuple[int, int], float]:
    """Format {(i, j): valeur} attendu par dwave-samplers et OpenJij.

    On rend la matrice triangulaire supérieure : Q[i, j] + Q[j, i] sur (i, j), i < j.
    """
    n = Q.shape[0]
    Qs = np.triu(Q) + np.triu(Q.T, k=1)
    i, j = np.nonzero(Qs)
    return {(int(a), int(b)): float(Qs[a, b]) for a, b in zip(i, j)}
