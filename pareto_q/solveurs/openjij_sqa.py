"""Recuit quantique simulé (SQA) avec OpenJij.

Algorithme classique qui imite un recuit quantique : le problème est copié en
plusieurs « tranches de Trotter » couplées entre elles, et on fait décroître
un champ transverse au lieu de faire seulement décroître la température.

Réglages utiles (passés au constructeur) :
- num_sweeps : nombre de balayages ;
- trotter : nombre de tranches. Le coût est proportionnel à num_sweeps * trotter ;
- num_threads : nombre de fils d'exécution.
"""

import numpy as np

from .base import Solveur
from ..probleme import vers_dictionnaire


class RecuitQuantiqueSimule(Solveur):
    nom = "recuit_quantique_simule"

    def _resoudre(self, Q, seed):
        # Import ici : le paquet reste utilisable sans openjij.
        from openjij import SQASampler

        n = Q.shape[0]
        qubo = vers_dictionnaire(Q)

        # Garder toutes les variables, même celles de coefficient nul
        for i in range(n):
            qubo.setdefault((i, i), 0.0)

        reponse = SQASampler().sample_qubo(
            qubo, num_reads=self.num_reads, seed=seed, **self.reglages
        )

        # Remettre les variables dans le bon ordre, une ligne par lecture
        position = {v: k for k, v in enumerate(reponse.variables)}
        ordre = [position[i] for i in range(n)]
        X = reponse.record.sample[:, ordre]
        return np.repeat(X, reponse.record.num_occurrences.astype(int), axis=0)
