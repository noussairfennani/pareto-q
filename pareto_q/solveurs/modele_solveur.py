"""MODÈLE à copier pour brancher un nouveau solveur.

1. Copier ce fichier, par exemple en `dwave_sa.py`, `openjij_sqa.py`...
2. Renommer la classe et `nom`.
3. Remplir `_resoudre` : recevoir Q (matrice numpy à MINIMISER), renvoyer un
   tableau numpy (num_reads, n) de 0/1.
4. Ajouter la classe dans `pareto_q/solveurs/__init__.py`.
5. Ajouter la bibliothèque dans `requirements.txt`.

Ne pas recalculer l'énergie ni chronométrer : la classe `Solveur` le fait,
pour que tous les solveurs soient mesurés de la même façon.

Exemple (recuit simulé de dwave-samplers) :

    from dwave.samplers import SimulatedAnnealingSampler
    from ..probleme import vers_dictionnaire

    class RecuitSimule(Solveur):
        nom = "sa"

        def _resoudre(self, Q, seed):
            sampleset = SimulatedAnnealingSampler().sample_qubo(
                vers_dictionnaire(Q), num_reads=self.num_reads,
                seed=seed, **self.reglages,
            )
            n = Q.shape[0]
            return sampleset.record.sample[:, :n]   # vérifier l'ordre des variables !

Attention : dwave-samplers range les variables dans l'ordre de `sampleset.variables`.
Si une variable n'apparaît dans aucun terme de Q, elle peut manquer. Vérifier
avec un petit test que la solution renvoyée a la bonne énergie.
"""

import numpy as np

from .base import Solveur


class MonSolveur(Solveur):
    nom = "a_renommer"

    def _resoudre(self, Q: np.ndarray, seed: int | None) -> np.ndarray:
        raise NotImplementedError("à compléter")
