"""Interface commune à tous les solveurs QUBO.

Chaque solveur (recuit simulé, tabou, recuit quantique simulé, bifurcation
simulée...) hérite de `Solveur` et implémente UNIQUEMENT `_resoudre`.
La classe de base s'occupe :
- de compter les appels (pour comparer les méthodes à budget égal) ;
- de mesurer le temps ;
- de recalculer les énergies avec la même formule pour tous les solveurs ;
- de noter la taille du problème envoyé au solveur.

Convention : le solveur reçoit une matrice Q à MINIMISER (x^T Q x).
"""

from __future__ import annotations

import time
from abc import ABC, abstractmethod
from dataclasses import dataclass

import numpy as np

from ..probleme import evaluer


@dataclass
class Resultat:
    X: np.ndarray          # solutions renvoyées, une par ligne (0/1)
    energies: np.ndarray   # x^T Q x pour chaque solution (à minimiser)
    temps: float           # secondes
    taille: int            # nombre de variables du problème envoyé au solveur
                           # (plus grand que n pour l'epsilon-contrainte, à cause des variables d'écart)

    @property
    def meilleure(self) -> np.ndarray:
        return self.X[np.argmin(self.energies)]

    @property
    def nb_differentes(self) -> int:
        return len(np.unique(self.X, axis=0))


class Solveur(ABC):
    nom = "solveur"

    def __init__(self, num_reads: int = 10, **reglages):
        self.num_reads = num_reads
        self.reglages = reglages
        self.nb_appels = 0

    def resoudre(self, Q: np.ndarray, seed: int | None = None) -> Resultat:
        """Un appel au solveur. Renvoie `num_reads` solutions."""
        self.nb_appels += 1
        debut = time.perf_counter()
        X = self._resoudre(np.asarray(Q, dtype=float), seed)
        temps = time.perf_counter() - debut
        X = np.atleast_2d(np.asarray(X)).astype(np.int8)
        return Resultat(X=X, energies=evaluer(Q, X).astype(float), temps=temps,
                        taille=int(Q.shape[0]))

    def remettre_a_zero(self) -> None:
        self.nb_appels = 0

    @abstractmethod
    def _resoudre(self, Q: np.ndarray, seed: int | None) -> np.ndarray:
        """À implémenter : renvoyer un tableau (num_reads, n) de 0/1."""
