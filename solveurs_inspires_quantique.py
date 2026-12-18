"""Solveurs inspirés du quantique - PIC PARETO-Q, semaine 1.
Convention : Q est une matrice carrée, énergie E(x) = x.T @ Q @ x
à MINIMISER, avec x dans {0,1}^n. Pour maximiser F, passer Q = -F.
L'interface retourne toutes les solutions échantillonnées (une ligne par essai).
Cette signature est provisoire : l'adapter au contrat du dépôt commun.
"""
from __future__ import annotations

import numpy as np


def validate_matrix(Q):
    Q = np.asarray(Q, dtype=float)
    if Q.ndim != 2 or Q.shape[0] != Q.shape[1] or Q.shape[0] == 0:
        raise ValueError("Q doit être une matrice carrée non vide.")
    if not np.isfinite(Q).all():
        raise ValueError("Q contient des coefficients non finis.")
    return Q


def as_qubo_dictionary(Q):
    """Convertit x.T @ Q @ x en dictionnaire QUBO (triangle supérieur).
    Q_ij + Q_ji est utilisé hors diagonale (pas de double comptage).
    On conserve toutes les diagonales, y compris nulles, pour garder n variables.
    """
    Q = validate_matrix(Q)
    n = len(Q)
    return {
        (i, j): float(Q[i, i] if i == j else Q[i, j] + Q[j, i])
        for i in range(n)
        for j in range(i, n)
        if i == j or Q[i, j] + Q[j, i] != 0
    }


def evaluate(Q, samples):
    """Évalue chaque solution selon la même convention matricielle."""
    Q = validate_matrix(Q)
    X = np.atleast_2d(np.asarray(samples))
    if X.shape[1] != len(Q):
        raise ValueError("Nombre de variables incompatible avec Q.")
    return np.einsum("bi,ij,bj->b", X, Q, X)


def validate_samples(samples, n):
    X = np.atleast_2d(np.asarray(samples))
    if X.shape[0] == 0 or X.shape[1] != n:
        raise ValueError(f"Le solveur n'a pas renvoyé de solutions de dimension {n}.")
    if not np.isin(X, [0, 1]).all():
        raise ValueError("Le solveur a renvoyé des valeurs non binaires.")
    return X.astype(np.int8)


def solve_openjij(Q, num_reads=32, seed=42, num_sweeps=100):
    """Recuit quantique simulé (SQA), exécuté sur matériel classique."""
    import openjij as oj
    Q = validate_matrix(Q)
    sampler = oj.SQASampler()
    response = sampler.sample_qubo(
        as_qubo_dictionary(Q),
        num_reads=int(num_reads),
        num_sweeps=int(num_sweeps),
        seed=int(seed),
    )
    # Le SampleSet peut ordonner les variables ou agréger les occurrences.
    order = [list(response.variables).index(i) for i in range(len(Q))]
    X = response.record.sample[:, order]
    occurrences = response.record.num_occurrences.astype(int)
    X = np.repeat(X, occurrences, axis=0)
    return validate_samples(X, len(Q))


def solve_simulated_bifurcation(Q, num_reads=32, seed=42, max_steps=100):
    """Bifurcation simulée discrète (dSB), sur CPU, tous les agents retournés."""
    import torch
    import simulated_bifurcation as sb
    Q = validate_matrix(Q)
    # x.T Q x = x.T ((Q+Q.T)/2) x : passer une matrice symétrique.
    Q_sym = (Q + Q.T) / 2
    torch.manual_seed(int(seed))
    matrix = torch.as_tensor(Q_sym, dtype=torch.float32, device="cpu")
    vectors, _ = sb.minimize(
        matrix,
        domain="binary",
        agents=int(num_reads),
        max_steps=int(max_steps),
        best_only=False,
        mode="discrete",
        heated=False,
        early_stopping=False,
        verbose=False,
        device="cpu",
    )
    if hasattr(vectors, "detach"):
        vectors = vectors.detach().cpu().numpy()
    return validate_samples(vectors, len(Q))
