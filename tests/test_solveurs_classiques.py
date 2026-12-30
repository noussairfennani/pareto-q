import numpy as np
import pytest

pytest.importorskip("dwave.samplers")

from pareto_q.solveurs import RecuitSimule, RechercheTabou


Q = np.array([
    [-3,  2, 0],
    [-1, -4, 0],
    [ 0,  0, 0]
])


@pytest.fixture(params=["recuit", "tabou"])
def solveur(request):
    pytest.importorskip("dwave.samplers")
    if request.param == "recuit":
        return RecuitSimule(num_reads=10)

    return RechercheTabou(
        num_reads=10,
        num_restarts=0,
        timeout=1000
    )


def test_forme(solveur):
    resultat = solveur.resoudre(Q, seed=42)
    assert resultat.X.shape == (10, 3)
    assert np.all(np.isin(resultat.X, [0, 1]))


def test_energie(solveur):
    resultat = solveur.resoudre(Q, seed=42)
    energies = [x @ Q @ x for x in resultat.X]

    np.testing.assert_allclose(resultat.energies, energies)
    assert np.min(resultat.energies) == -6


def test_reproductibilite(solveur):
    r1 = solveur.resoudre(Q, seed=42)
    r2 = solveur.resoudre(Q, seed=42)

    np.testing.assert_array_equal(r1.X, r2.X)
