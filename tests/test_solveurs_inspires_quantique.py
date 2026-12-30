import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from pareto_q import evaluer, generer
from pareto_q.solveurs import BifurcationSimulee, RecuitQuantiqueSimule

RACINE = Path(__file__).resolve().parents[1]

# Matrice non symétrique, avec une variable (la 3e) absente de tous les termes.
Q = np.array([
    [-3,  2, 0],
    [-1, -4, 0],
    [ 0,  0, 0]
])


@pytest.fixture(params=["sqa", "bifurcation"])
def solveur(request):
    if request.param == "sqa":
        pytest.importorskip("openjij")
        return RecuitQuantiqueSimule(num_reads=10, num_sweeps=100)
    pytest.importorskip("simulated_bifurcation")
    return BifurcationSimulee(num_reads=10, max_steps=1000)


def test_forme(solveur):
    resultat = solveur.resoudre(Q, seed=42)
    assert resultat.X.shape == (10, 3)
    assert np.all(np.isin(resultat.X, [0, 1]))
    assert solveur.nb_appels == 1


def test_energie(solveur):
    resultat = solveur.resoudre(Q, seed=42)
    np.testing.assert_allclose(resultat.energies, [x @ Q @ x for x in resultat.X])
    assert np.min(resultat.energies) == -6


def test_reproductibilite(solveur):
    inst = generer(40, 0.8, 0.0, seed=1)
    r1 = solveur.resoudre(-inst.Q1, seed=42)
    r2 = solveur.resoudre(-inst.Q1, seed=42)
    np.testing.assert_array_equal(r1.X, r2.X)


def test_ordre_des_variables(solveur):
    """Matrice diagonale : on connaît la solution, variable par variable."""
    diag = np.array([5, -5, 3, -3, 1, -1, 7, -7, 2, -2, 4, -4])
    resultat = solveur.resoudre(np.diag(diag), seed=0)
    np.testing.assert_array_equal(resultat.meilleure, (diag < 0).astype(int))


def test_optimum_petite_instance(solveur):
    inst = generer(12, 0.8, 0.0, seed=3)
    toutes = (np.arange(2 ** 12)[:, None] >> np.arange(12)) & 1
    optimum = evaluer(-inst.Q1, toutes).min()
    solveur.num_reads = 50
    assert solveur.resoudre(-inst.Q1, seed=0).energies.min() == optimum


def test_imports_a_la_demande():
    """Importer le paquet ne doit charger aucune bibliothèque de solveur."""
    code = ("import sys, pareto_q.solveurs; "
            "assert not {'dwave.samplers', 'openjij', 'torch', 'simulated_bifurcation'} & set(sys.modules)")
    subprocess.run([sys.executable, "-c", code], cwd=RACINE, check=True)
