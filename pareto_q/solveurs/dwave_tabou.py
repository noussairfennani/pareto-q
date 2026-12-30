import numpy as np

from .base import Solveur
from ..probleme import vers_dictionnaire


class RechercheTabou(Solveur):
    nom = "recherche_tabou"

    def _resoudre(self, Q, seed):
        # Import ici : le paquet reste utilisable sans dwave-samplers.
        from dwave.samplers import TabuSampler

        qubo = vers_dictionnaire(Q)
        n = Q.shape[0]

        # Garder toutes les variables
        for i in range(n):
            qubo.setdefault((i, i), 0.0)

        sampler = TabuSampler()
        sampleset = sampler.sample_qubo(
            qubo,
            num_reads=self.num_reads,
            seed=seed,
            **self.reglages
        )

        # Remettre les variables dans le bon ordre
        ordre = [sampleset.variables.index(i) for i in range(n)]
        return sampleset.record.sample[:, ordre].astype(np.int8)
