"""Dominance, front de Pareto et front exact (deux critères à maximiser)."""

from __future__ import annotations

import numpy as np

from .probleme import evaluer_objectifs


def non_domines(F: np.ndarray) -> np.ndarray:
    """Indices des points non dominés de F (nb_points, 2), en maximisation.

    Les doublons ne sont gardés qu'une fois. Coût O(m log m).
    """
    F = np.asarray(F)
    if len(F) == 0:
        return np.array([], dtype=int)
    # Tri par f1 décroissant, puis f2 décroissant.
    ordre = np.lexsort((-F[:, 1], -F[:, 0]))
    garde = []
    meilleur_f2 = -np.inf
    for idx in ordre:
        if F[idx, 1] > meilleur_f2:
            garde.append(idx)
            meilleur_f2 = F[idx, 1]
    return np.array(garde, dtype=int)


def nb_compromis(F: np.ndarray) -> int:
    """Nombre de compromis trouvés : points non dominés et différents."""
    return len(non_domines(F))


def filtrer_front(X: np.ndarray, F: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Garde seulement les solutions non dominées (et leurs valeurs)."""
    idx = non_domines(F)
    return X[idx], F[idx]


def _toutes_solutions(debut: int, fin: int, n: int) -> np.ndarray:
    k = np.arange(debut, fin, dtype=np.int64)
    return ((k[:, None] >> np.arange(n)) & 1).astype(np.int8)


def front_exact(Q1: np.ndarray, Q2: np.ndarray, taille_bloc: int = 1 << 16):
    """Front de Pareto exact par énumération des 2^n solutions.

    Utilisable jusqu'à n ≈ 22-25 (2^25 ≈ 33 millions de solutions).
    Renvoie (X, F) triés par f1 décroissant.
    """
    n = Q1.shape[0]
    if n > 26:
        raise ValueError("énumération trop longue au-delà de n = 26")
    X_front = np.zeros((0, n), dtype=np.int8)
    F_front = np.zeros((0, 2), dtype=np.int64)
    total = 1 << n
    for debut in range(0, total, taille_bloc):
        X = _toutes_solutions(debut, min(debut + taille_bloc, total), n)
        F = evaluer_objectifs(Q1, Q2, X)
        X, F = filtrer_front(X, F)  # on réduit le bloc avant de fusionner
        X_front, F_front = filtrer_front(
            np.vstack([X_front, X]), np.vstack([F_front, F])
        )
    return X_front, F_front
