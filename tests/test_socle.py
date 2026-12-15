import itertools
from pathlib import Path

import numpy as np
import pytest

from pareto_q import (charger, charger_dat, evaluer, evaluer_objectifs, front_exact, nb_compromis,
                      generer, hypervolume, non_domines, sauvegarder_dat,
                      somme_ponderee, vers_dictionnaire)
from pareto_q.solveurs import DescenteLocale, SolveurAleatoire


def toutes(n):
    return np.array(list(itertools.product([0, 1], repeat=n)), dtype=np.int8)


DONNEES = Path(__file__).parent / "donnees"


def test_generation_reproductible():
    a = generer(30, 0.5, 0.3, seed=4)
    b = generer(30, 0.5, 0.3, seed=4)
    assert np.array_equal(a.Q1, b.Q1) and np.array_equal(a.Q2, b.Q2)
    assert a.Q1.min() >= -100 and a.Q1.max() <= 100
    assert a.nom == "mubqp_0.3_2_30_0.5_4"   # même convention que MOCObench


@pytest.mark.parametrize("rho", [-0.9, -0.5, 0.0, 0.5, 0.9])
def test_densite_et_correlation(rho):
    # Grâce à la correction R = 2 sin(pi/6 rho), la corrélation des valeurs
    # (uniformes sur [-100, 100]) vaut rho.
    inst = generer(300, 0.4, rho, seed=0)
    masque = (inst.Q1 != 0) | (inst.Q2 != 0)
    assert abs(masque.mean() - 0.4) < 0.01
    c = np.corrcoef(inst.Q1[masque], inst.Q2[masque])[0, 1]
    assert abs(c - rho) < 0.03


def test_lecture_instance_officielle():
    """Fichier d'exemple publié avec le générateur officiel (MOCObench)."""
    inst = charger_dat(DONNEES / "instance_officielle_exemple.dat")
    assert (inst.n, inst.rho, inst.d) == (8, -0.9, 0.8)
    # Lignes 1 et 2 du fichier : « 67 30 » puis « -92 -73 » = cases (1,1) et (2,1).
    assert (inst.Q1[0, 0], inst.Q2[0, 0]) == (67, 30)
    assert (inst.Q1[1, 0], inst.Q2[1, 0]) == (-92, -73)


def test_dat_aller_retour(tmp_path):
    inst = generer(12, 0.8, -0.5, seed=3)
    chemin = sauvegarder_dat(inst, tmp_path / f"{inst.nom}.dat")
    relu = charger(chemin)
    assert np.array_equal(relu.Q1, inst.Q1) and np.array_equal(relu.Q2, inst.Q2)
    assert (relu.n, relu.d, relu.rho, relu.seed) == (12, 0.8, -0.5, 3)


def test_evaluer():
    Q = np.array([[1, 2], [3, 4]])
    assert list(evaluer(Q, toutes(2))) == [0, 4, 1, 10]


def test_somme_ponderee_signe():
    inst = generer(8, 1.0, 0.0, seed=2)
    X = toutes(8)
    F = evaluer_objectifs(inst.Q1, inst.Q2, X)
    Q = somme_ponderee(inst.Q1, inst.Q2, 0.3)
    # minimiser Q revient à maximiser 0.3 f1 + 0.7 f2
    assert np.argmin(evaluer(Q, X)) == np.argmax(0.3 * F[:, 0] + 0.7 * F[:, 1])


def test_vers_dictionnaire_meme_energie():
    inst = generer(6, 1.0, 0.0, seed=3)
    Q = somme_ponderee(inst.Q1, inst.Q2, 0.5)
    dico = vers_dictionnaire(Q)
    for x in toutes(6):
        e = sum(v * x[i] * x[j] for (i, j), v in dico.items())
        assert e == pytest.approx(evaluer(Q, x)[0])


def test_non_domines():
    F = np.array([[1, 5], [2, 4], [2, 3], [0, 0], [3, 1], [1, 5]])
    assert sorted(map(tuple, F[non_domines(F)])) == [(1, 5), (2, 4), (3, 1)]
    assert nb_compromis(F) == 3   # le doublon (1, 5) compte une fois


def test_front_exact_contre_force_brute():
    inst = generer(10, 0.6, -0.5, seed=7)
    X, F = front_exact(inst.Q1, inst.Q2, taille_bloc=64)  # plusieurs blocs
    tout_F = evaluer_objectifs(inst.Q1, inst.Q2, toutes(10))
    attendu = {tuple(p) for p in tout_F[non_domines(tout_F)]}
    assert {tuple(p) for p in F} == attendu
    assert np.array_equal(evaluer_objectifs(inst.Q1, inst.Q2, X), F)


def test_hypervolume():
    assert hypervolume([[1, 1]], (0, 0)) == 1
    # deux rectangles 2x1 et 1x2 qui se chevauchent sur 1x1 -> 3
    assert hypervolume([[2, 1], [1, 2]], (0, 0)) == 3
    assert hypervolume([[2, 1], [1, 2], [1, 1]], (0, 0)) == 3  # point dominé
    assert hypervolume([[-1, 5]], (0, 0)) == 0                 # sous la référence


def test_solveurs_et_compteur():
    inst = generer(40, 0.8, 0.0, seed=1)
    Q = somme_ponderee(inst.Q1, inst.Q2, 0.5)
    alea, desc = SolveurAleatoire(num_reads=20), DescenteLocale(num_reads=20)
    r_alea, r_desc = alea.resoudre(Q, seed=0), desc.resoudre(Q, seed=0)
    desc.resoudre(Q, seed=1)
    assert r_desc.X.shape == (20, 40)
    assert r_desc.taille == 40
    assert desc.nb_appels == 2 and alea.nb_appels == 1
    assert r_desc.energies.min() < r_alea.energies.min()


def test_descente_optimum_local():
    inst = generer(25, 0.8, 0.0, seed=5)
    Q = somme_ponderee(inst.Q1, inst.Q2, 0.5)
    res = DescenteLocale(num_reads=3).resoudre(Q, seed=0)
    for x, e in zip(res.X, res.energies):
        for i in range(25):
            y = x.copy()
            y[i] ^= 1
            assert evaluer(Q, y)[0] >= e - 1e-9
