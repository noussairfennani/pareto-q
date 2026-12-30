import numpy as np

from .base import Solveur
from ..probleme import vers_dictionnaire


class RecuitSimule(Solveur):
    nom = "recuit_simule"

    def _resoudre(self, Q, seed):
        # Import ici : le paquet reste utilisable sans dwave-samplers.
        from dwave.samplers import SimulatedAnnealingSampler

        qubo = vers_dictionnaire(Q)
        n = Q.shape[0]

        # Garder toutes les variables, meme celles de coefficient nul
        for i in range(n):
            qubo.setdefault((i, i), 0.0)

        sampler = SimulatedAnnealingSampler()
        sampleset = sampler.sample_qubo(
            qubo,
            num_reads=self.num_reads,
            seed=seed,
            **self.reglages
        )

        # Remettre les variables dans le bon ordre
        ordre = [sampleset.variables.index(i) for i in range(n)]
        return sampleset.record.sample[:, ordre].astype(np.int8)
