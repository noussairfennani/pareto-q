"""Comparaison des 6 solveurs sur le mUBQP à un seul critère, dans les mêmes conditions.

Même protocole que scripts/comparer_solveurs_classiques.py (Ahlam) : on maximise Q1
puis Q2 séparément, 100 lectures par appel, 10 graines (0 à 9).

Expériences :
  communes   les instances du dépôt (n = 18, n = 128) + une instance n = 1000
  matrices   effet de la taille, de la densité et de la corrélation
  budget     qualité obtenue selon le temps de calcul accordé à chaque solveur
  taille     temps et mémoire quand n augmente (n = 1000, 2000, 4000 ; 10 lectures)
  reproductibilite   deux appels avec la même graine donnent-ils les mêmes solutions ?

Pour n = 1000, l'instance officielle MOCObench est utilisée si elle a été téléchargée
(scripts/telecharger_instances_officielles.py). Sinon une instance de même taille, même
densité et même corrélation est générée (graine 1) : elle porte un autre nom.

Réglages équitables : 1 000 passages sur toutes les variables par lecture pour les trois
solveurs itératifs (recuit : 1 000 balayages ; SQA : 125 balayages x 8 tranches ;
bifurcation : 1 000 étapes). Un seul fil d'exécution pour tous.

Usage : python scripts/comparer_solveurs.py communes|matrices|budget|taille|reproductibilite [--rapide]
Sortie : resultats/tableaux/comparatif_<experience>.csv
"""

import os

# Un seul fil d'exécution pour tous les solveurs (à fixer AVANT d'importer numpy).
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"

import csv  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

from pareto_q import charger, generer, somme_ponderee  # noqa: E402
from pareto_q.solveurs import (BifurcationSimulee, DescenteLocale, RechercheTabou,  # noqa: E402
                               RecuitQuantiqueSimule, RecuitSimule, SolveurAleatoire)

TABLEAUX = RACINE / "resultats" / "tableaux"

# Réglages de référence. Les quatre premiers sont exactement ceux d'Ahlam.
REFERENCE = [
    (SolveurAleatoire, {}),
    (DescenteLocale, {}),
    (RecuitSimule, {"num_sweeps": 1000}),
    (RechercheTabou, {"timeout": 20}),
    (RecuitQuantiqueSimule, {"num_sweeps": 125, "trotter": 8, "num_threads": 1}),
    (BifurcationSimulee, {"max_steps": 1000, "mode": "discrete"}),
]

# Expérience « budget » : (classe, réglages, nombre de lectures).
BUDGETS = (
    [(DescenteLocale, {}, r) for r in (100, 300, 1000, 3000)]
    + [(RecuitSimule, {"num_sweeps": s}, 100) for s in (10, 30, 100, 300, 1000)]
    + [(RechercheTabou, {"timeout": t}, 100) for t in (1, 5, 20, 50)]
    + [(RecuitQuantiqueSimule, {"num_sweeps": s, "trotter": 8, "num_threads": 1}, 100)
       for s in (4, 12, 38, 125, 375)]
    + [(BifurcationSimulee, {"max_steps": s, "mode": "discrete"}, 100)
       for s in (100, 300, 1000, 3000)]
    + [(BifurcationSimulee, {"max_steps": 1000, "mode": "ballistic"}, 100)]
)

# Expérience « taille » : le tabou est aussi testé avec plus de temps par lecture.
TAILLES = REFERENCE[1:] + [(RechercheTabou, {"timeout": 200}), (RechercheTabou, {"timeout": 1000})]


def echauffer(solveurs):
    """Premier appel non mesuré : il charge les bibliothèques, ce qui fausserait le temps."""
    for s in solveurs:
        s.resoudre(-np.eye(4), seed=0)


def problemes_communs():
    """(instance, critère, matrice à MINIMISER, optimum exact ou None, origine)"""
    chemins = sorted((RACINE / "instances" / "petites").glob("*.npz"))
    chemins += sorted((RACINE / "instances" / "moyennes").glob("*.npz"))
    for chemin in chemins:
        inst = charger(chemin)
        optima = [None, None]
        if inst.n <= 25:
            with np.load(RACINE / "instances" / "fronts_exacts" / f"{inst.nom}_front.npz") as f:
                optima = f["F"].max(axis=0).tolist()
        for k, Q in enumerate(inst.matrices):
            yield inst, f"Q{k + 1}", -Q, optima[k], "commune"
    inst, origine = grande_instance()
    for k, Q in enumerate(inst.matrices):
        yield inst, f"Q{k + 1}", -Q, None, origine


def grande_instance():
    officielle = RACINE / "instances" / "officielles" / "mubqp_0.0_2_1000_0.8_0.npz"
    if officielle.exists():
        return charger(officielle), "officielle"
    print("Instance officielle n = 1000 absente : instance générée (graine 1) à la place.")
    return generer(1000, 0.8, 0.0, seed=1), "generee"


def problemes_matrices():
    # Taille x densité : un seul critère, la corrélation n'intervient pas.
    for n in (64, 128, 256, 512):
        for d in (0.1, 0.4, 0.8):
            inst = generer(n, d, 0.0, seed=1)
            for k, Q in enumerate(inst.matrices):
                yield inst, f"Q{k + 1}", -Q, None, "generee"
    # Corrélation : elle n'agit que si les deux critères sont mélangés (ici w = 0.5).
    for rho in (-0.5, 0.0, 0.5):
        inst = generer(256, 0.8, rho, seed=1)
        yield inst, "w=0.5", somme_ponderee(inst.Q1, inst.Q2, 0.5), None, "generee"


def mesurer(probleme, solveurs, graines):
    """Lance tous les solveurs sur un problème ; la référence est l'optimum exact s'il
    est connu, sinon la meilleure valeur trouvée par l'ensemble des solveurs."""
    inst, critere, Q, optimum, origine = probleme
    essais = [(s, g, s.resoudre(Q, seed=g)) for s in solveurs for g in graines]
    trouvee = max(-float(r.energies.min()) for _, _, r in essais)
    if optimum is not None and trouvee > optimum + 1e-8:
        raise ValueError("Optimum dépassé")
    reference = float(optimum) if optimum is not None else trouvee
    lignes = []
    for s, g, r in essais:
        valeurs = -r.energies
        proches = valeurs >= reference - 0.01 * abs(reference)
        lignes.append({
            "instance": inst.nom, "origine": origine, "n": inst.n, "d": inst.d, "rho": inst.rho,
            "critere": critere, "solveur": s.nom, "reglages": json.dumps(s.reglages),
            "graine": g, "num_reads": s.num_reads,
            "meilleure_valeur": float(valeurs.max()), "moyenne_valeurs": float(valeurs.mean()),
            "reference": reference,
            "type_reference": "optimum exact" if optimum is not None else "meilleure connue",
            "lectures_reference": int((valeurs >= reference - 1e-8).sum()),
            "temps_s": round(r.temps, 6),
            "solutions_differentes": r.nb_differentes,
            "differentes_a_1pct": len(np.unique(r.X[proches], axis=0)) if proches.any() else 0,
        })
    print(inst.nom, critere, "OK", flush=True)
    return lignes


def ecrire(lignes, nom):
    TABLEAUX.mkdir(parents=True, exist_ok=True)
    sortie = TABLEAUX / f"comparatif_{nom}.csv"
    with open(sortie, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0]))
        w.writeheader()
        w.writerows(lignes)
    print(f"{len(lignes)} lignes : {sortie}")


def experience_simple(problemes, graines, num_reads, nom):
    solveurs = [classe(num_reads=num_reads, **reglages) for classe, reglages in REFERENCE]
    echauffer(solveurs)
    lignes = []
    for p in problemes:
        lignes += mesurer(p, solveurs, graines)
        ecrire(lignes, nom)   # sauvegarde au fur et à mesure


def experience_budget(graines, nom):
    solveurs = [classe(num_reads=r, **reglages) for classe, reglages, r in BUDGETS]
    echauffer(solveurs)
    lignes = []
    for p in problemes_communs():
        if p[0].n >= 128 and p[1] == "Q1":
            lignes += mesurer(p, solveurs, graines)
            ecrire(lignes, nom)


def experience_taille(nom, tailles, limite_s=600):
    """Chaque essai tourne dans un processus séparé pour mesurer sa mémoire maximale."""
    lignes = []
    with tempfile.TemporaryDirectory() as dossier:
        for n in tailles:
            chemin = Path(dossier) / f"Q_{n}.npy"
            np.save(chemin, -generer(n, 0.8, 0.0, seed=1).Q1)
            for i, (classe, reglages) in enumerate(TAILLES):
                ligne = {"n": n, "solveur": classe.nom, "reglages": json.dumps(reglages),
                         "num_reads": 10, "statut": "ok",
                         "temps_s": None, "memoire_max_mo": None, "meilleure_valeur": None}
                try:
                    p = subprocess.run([sys.executable, __file__, "_un_essai", str(i), str(chemin)],
                                       capture_output=True, text=True, timeout=limite_s)
                    if p.returncode == 0:
                        ligne.update(json.loads(p.stdout.strip().splitlines()[-1]))
                    else:
                        ligne["statut"] = f"échec (code {p.returncode})"
                except subprocess.TimeoutExpired:
                    ligne["statut"] = f"plus de {limite_s} s"
                lignes.append(ligne)
                print(ligne, flush=True)
                ecrire(lignes, nom)


def experience_reproductibilite(nom, n_max):
    """Le tabou limité en temps dépend de l'horloge ; limité par num_restarts, non."""
    essais = REFERENCE[1:] + [(RechercheTabou, {"num_restarts": 0, "timeout": 600000})]
    solveurs = [classe(num_reads=100, **reglages) for classe, reglages in essais]
    echauffer(solveurs)
    lignes = []
    for inst, critere, Q, _, origine in problemes_communs():
        if critere != "Q1" or not 128 <= inst.n <= n_max:
            continue
        for s in solveurs:
            a, b = s.resoudre(Q, seed=3), s.resoudre(Q, seed=3)
            lignes.append({
                "instance": inst.nom, "origine": origine, "n": inst.n, "solveur": s.nom,
                "reglages": json.dumps(s.reglages), "num_reads": s.num_reads,
                "identiques": bool(np.array_equal(a.X, b.X)),
                "meilleure_valeur": -float(a.energies.min()),
                "lectures_a_la_meilleure": int((a.energies == a.energies.min()).sum()),
                "temps_s": round((a.temps + b.temps) / 2, 3)})
            print(lignes[-1], flush=True)
            ecrire(lignes, nom)


def un_essai(indice, chemin):
    classe, reglages = TAILLES[indice]
    solveur = classe(num_reads=10, **reglages)
    echauffer([solveur])
    r = solveur.resoudre(np.load(chemin), seed=0)
    try:
        import resource   # absent sous Windows : la mémoire n'est alors pas mesurée
        memoire = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        memoire = round(memoire / (1024 ** 2 if sys.platform == "darwin" else 1024))
    except ImportError:
        memoire = None
    print(json.dumps({"temps_s": round(r.temps, 3), "memoire_max_mo": memoire,
                      "meilleure_valeur": -float(r.energies.min())}))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "_un_essai":
        return un_essai(int(sys.argv[2]), sys.argv[3])
    rapide = "--rapide" in sys.argv
    choix = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(choix) != 1 or choix[0] not in ("communes", "matrices", "budget", "taille",
                                            "reproductibilite"):
        sys.exit(__doc__)
    exp, suffixe = choix[0], "_test" if rapide else ""
    if exp == "taille":
        experience_taille(exp + suffixe, (200,) if rapide else (1000, 2000, 4000))
    elif exp == "reproductibilite":
        experience_reproductibilite(exp + suffixe, 128 if rapide else 1000)
    elif exp == "budget":
        experience_budget(range(1 if rapide else 5), exp + suffixe)
    else:
        problemes = problemes_communs() if exp == "communes" else problemes_matrices()
        if rapide:
            problemes = (p for p in problemes if p[0].n <= 128)
        experience_simple(problemes, range(1 if rapide else 10), 10 if rapide else 100,
                          exp + suffixe)


if __name__ == "__main__":
    main()
