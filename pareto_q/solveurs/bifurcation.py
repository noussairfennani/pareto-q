"""Bifurcation simulée (SB) avec simulated-bifurcation (PyTorch).

Algorithme classique inspiré d'oscillateurs quantiques : chaque variable est une
position continue qui bifurque peu à peu vers l'une de ses deux valeurs. Tous les
« agents » (ici : les lectures) avancent ensemble par produits de matrices.

Réglages utiles (passés au constructeur) :
- max_steps : nombre d'étapes ;
- mode : "discrete" (dSB, par défaut ici) ou "ballistic" (bSB) ;
- early_stopping : arrêt anticipé, désactivé ici pour que le budget soit fixe.
"""

from .base import Solveur


class BifurcationSimulee(Solveur):
    nom = "bifurcation_simulee"

    def _resoudre(self, Q, seed):
        # Import ici : le paquet reste utilisable sans torch.
        import simulated_bifurcation as sb
        import torch

        reglages = {"mode": "discrete", "max_steps": 1000, "early_stopping": False,
                    **self.reglages}
        # x^T Q x ne change pas si on symétrise Q.
        matrice = torch.as_tensor((Q + Q.T) / 2, dtype=torch.float32)

        # La graine est fixée sans modifier le générateur global de torch.
        with torch.random.fork_rng(devices=[]):
            if seed is None:
                torch.seed()
            else:
                torch.manual_seed(int(seed))
            X, _ = sb.minimize(matrice, domain="binary", agents=self.num_reads,
                               best_only=False, verbose=False, **reglages)
        return X.cpu().numpy().round()
