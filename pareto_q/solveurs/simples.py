"""Solveurs de base, sans dépendance externe.

Ils servent à tester la chaîne complète et de point de comparaison :
un vrai solveur doit faire nettement mieux qu'eux.
Les solveurs étudiés (SA, tabou, SQA, SB) vont dans des fichiers séparés,
en suivant le même modèle.
"""

from __future__ import annotations

import numpy as np

from .base import Solveur


class SolveurAleatoire(Solveur):
    """Tire des solutions au hasard."""

    nom = "aleatoire"

    def _resoudre(self, Q, seed):
        rng = np.random.default_rng(seed)
        return rng.integers(0, 2, size=(self.num_reads, Q.shape[0]))


class DescenteLocale(Solveur):
    """Part d'une solution au hasard et change un bit tant que ça améliore."""

    nom = "descente"

    def _resoudre(self, Q, seed):
        rng = np.random.default_rng(seed)
        n = Q.shape[0]
        S = Q + Q.T
        diag = np.diag(Q)
        sorties = np.empty((self.num_reads, n), dtype=np.int8)
        for r in range(self.num_reads):
            x = rng.integers(0, 2, size=n).astype(float)
            champ = S @ x  # sum_j (Q_ij + Q_ji) x_j
            while True:
                # Variation d'énergie si on inverse le bit i.
                delta = (1 - 2 * x) * (champ - 2 * diag * x + diag)
                i = int(np.argmin(delta))
                if delta[i] >= -1e-12:
                    break
                pas = 1 - 2 * x[i]
                x[i] += pas
                champ += S[:, i] * pas
            sorties[r] = x
        return sorties
