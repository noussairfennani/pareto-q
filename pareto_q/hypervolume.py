"""Hypervolume en deux dimensions (maximisation).

L'hypervolume est l'aire dominée par le front et bornée par un point de
référence `ref` moins bon que tous les points. Plus il est grand, meilleur est le front.

Pour comparer des méthodes sur une même instance, il faut TOUJOURS utiliser le
même point de référence et la même normalisation : utiliser `bornes_instance`
une fois par instance (à partir du front exact ou du front de référence),
puis `hypervolume_normalise`.
"""

from __future__ import annotations

import numpy as np

from .pareto import non_domines


def hypervolume(F: np.ndarray, ref) -> float:
    """Aire dominée par les points F (nb_points, 2) au-dessus de ref = (r1, r2)."""
    F = np.asarray(F, dtype=float)
    if len(F) == 0:
        return 0.0
    r1, r2 = float(ref[0]), float(ref[1])
    F = F[(F[:, 0] > r1) & (F[:, 1] > r2)]
    if len(F) == 0:
        return 0.0
    F = F[non_domines(F)]           # f1 décroissant, f2 croissant
    F = F[np.argsort(F[:, 0])]      # f1 croissant, donc f2 décroissant
    aire = 0.0
    f1_prec = r1
    for f1, f2 in F:
        aire += (f1 - f1_prec) * (f2 - r2)
        f1_prec = f1
    return aire


def bornes_instance(F_reference: np.ndarray, marge: float = 0.1):
    """Point idéal et point de référence à partir d'un front de référence.

    Le point de référence est le nadir reculé de `marge` fois l'étendue,
    pour que les points extrêmes comptent dans l'hypervolume.
    """
    F = np.asarray(F_reference, dtype=float)
    ideal = F.max(axis=0)
    nadir = F.min(axis=0)
    etendue = np.where(ideal > nadir, ideal - nadir, 1.0)
    ref = nadir - marge * etendue
    return ideal, ref


def hypervolume_normalise(F: np.ndarray, ideal, ref) -> float:
    """Hypervolume ramené entre 0 et 1 (1 = la boîte ideal/ref entière)."""
    ideal = np.asarray(ideal, dtype=float)
    ref = np.asarray(ref, dtype=float)
    boite = np.prod(ideal - ref)
    return hypervolume(F, ref) / boite
