"""Analyse des résultats de scripts/comparer_solveurs.py : synthèses, tests, figures.

Mesures :
- ecart_pct     écart entre la meilleure des lectures et la référence (%)
- reussite_pct  part des appels (graines) qui atteignent la référence
- lecture_pct   part des lectures qui atteignent la référence
- tts_s         « temps pour réussir » : temps de calcul nécessaire pour avoir 99 % de
                chances d'atteindre la référence, en répétant des lectures indépendantes :
                temps d'une lecture x ln(0.01) / ln(1 - p), avec p = lecture_pct / 100.
                Il réunit qualité et vitesse en un seul nombre. Vide si jamais atteinte.

Usage : python scripts/analyser_solveurs.py
Sortie : resultats/tableaux/synthese_*.csv et resultats/figures/comparatif_*.png
"""

from itertools import combinations
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import friedmanchisquare, wilcoxon  # noqa: E402

RACINE = Path(__file__).resolve().parents[1]
TABLEAUX = RACINE / "resultats" / "tableaux"
FIGURES = RACINE / "resultats" / "figures"

NOMS = {"aleatoire": "Aléatoire", "descente": "Descente locale", "recuit_simule": "Recuit simulé",
        "recherche_tabou": "Tabou", "recuit_quantique_simule": "SQA",
        "bifurcation_simulee": "Bifurcation"}
COULEURS = {"descente": "#2a78d6", "recuit_simule": "#eb6834", "recherche_tabou": "#1baf7a",
            "recuit_quantique_simule": "#eda100", "bifurcation_simulee": "#e87ba4"}
MARQUES = {"descente": "o", "recuit_simule": "s", "recherche_tabou": "^",
           "recuit_quantique_simule": "D", "bifurcation_simulee": "v"}


def lire(nom):
    df = pd.read_csv(TABLEAUX / f"comparatif_{nom}.csv")
    df["ecart_pct"] = 100 * (df.reference - df.meilleure_valeur) / df.reference.abs()
    df["ecart_moyen_lectures_pct"] = 100 * (df.reference - df.moyenne_valeurs) / df.reference.abs()
    df["atteint"] = df.lectures_reference > 0
    return df


def tts(temps, lectures, reussies):
    """Temps pour réussir à 99 %, à partir de totaux sur plusieurs appels."""
    if reussies == 0:
        return np.nan
    p, une_lecture = reussies / lectures, temps / lectures
    return une_lecture * max(1.0, np.log(0.01) / np.log1p(-p)) if p < 1 else une_lecture


def synthese(df, cles):
    par_matrice = df.groupby(["instance", "critere", *cles], sort=False)
    m = par_matrice.agg(
        ecart_pct=("ecart_pct", "mean"), atteint=("atteint", "mean"),
        lectures_reference=("lectures_reference", "sum"), lectures=("num_reads", "sum"),
        temps_s=("temps_s", "mean"), temps_total=("temps_s", "sum"),
        ecart_moyen_lectures_pct=("ecart_moyen_lectures_pct", "mean"),
        solutions_differentes=("solutions_differentes", "mean"),
        differentes_a_1pct=("differentes_a_1pct", "mean")).reset_index()
    m["tts_s"] = [tts(*v) for v in zip(m.temps_total, m.lectures, m.lectures_reference)]
    m["lecture_pct"] = 100 * m.lectures_reference / m.lectures
    m["reussite_pct"] = 100 * m.atteint
    g = m.groupby(cles, sort=False).agg(
        matrices=("ecart_pct", "size"), ecart_pct=("ecart_pct", "mean"),
        reussite_pct=("reussite_pct", "mean"), lecture_pct=("lecture_pct", "mean"),
        ecart_moyen_lectures_pct=("ecart_moyen_lectures_pct", "mean"),
        temps_s=("temps_s", "mean"),
        # Une seule matrice jamais résolue : pas de moyenne possible.
        tts_s=("tts_s", lambda v: v.mean() if v.notna().all() else np.nan),
        solutions_differentes=("solutions_differentes", "mean"),
        differentes_a_1pct=("differentes_a_1pct", "mean")).reset_index()
    return g, m


def tests_statistiques(m, mesure):
    """Friedman puis Wilcoxon apparié avec correction de Holm. Unité = une matrice."""
    t = m[m.solveur != "aleatoire"].pivot_table(index=["instance", "critere"], columns="solveur",
                                                values=mesure)
    lignes = [{"mesure": mesure, "comparaison": "Friedman (5 solveurs)", "matrices": len(t),
               "p": friedmanchisquare(*[t[c] for c in t]).pvalue}]
    paires = []
    for a, b in combinations(t.columns, 2):
        diff = t[a] - t[b]
        p = 1.0 if np.allclose(diff, 0) else wilcoxon(t[a], t[b], zero_method="zsplit").pvalue
        paires.append({"mesure": mesure, "comparaison": f"{a} / {b}", "matrices": len(t), "p": p,
                       "mediane_a": t[a].median(), "mediane_b": t[b].median(),
                       "a_plus_petit": int((diff < -1e-12).sum()),
                       "b_plus_petit": int((diff > 1e-12).sum())})
    paires.sort(key=lambda r: r["p"])
    courant = 0.0
    for i, r in enumerate(paires):
        courant = max(courant, min(1.0, r["p"] * (len(paires) - i)))
        r["p_holm"] = courant
    return lignes + paires


def style(ax):
    ax.grid(color="0.9", lw=0.6)
    ax.set_axisbelow(True)
    for c in ("top", "right"):
        ax.spines[c].set_visible(False)


def figure_budget(b):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4))
    for ax, n in zip(axes, sorted(b.n.unique())):
        for s, c in COULEURS.items():
            d = b[(b.n == n) & (b.solveur == s) & ~b.reglages.str.contains("ballistic")]
            d = d.sort_values("temps_s")
            ax.plot(d.temps_s, d.ecart_pct, color=c,
                    marker=MARQUES[s], ms=6, lw=2, label=NOMS[s])
        ax.set_xscale("log")
        ax.set_yscale("symlog", linthresh=0.01)
        ax.set_ylim(bottom=-0.002)
        ax.set_yticks([0, 0.01, 0.1, 1, 10], ["0", "0,01", "0,1", "1", "10"])
        ax.set_title(f"n = {n}", loc="left")
        ax.set_xlabel("Temps par appel (s, échelle log)")
        style(ax)
    axes[0].set_ylabel("Écart à la meilleure valeur connue (%)")
    axes[1].legend(frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(FIGURES / "comparatif_budget.png", dpi=180)


def figure_matrices(g):
    densites = sorted(g.d.unique())
    fig, axes = plt.subplots(1, len(densites), figsize=(11, 4), sharey=True)
    for ax, d in zip(axes, densites):
        for s, c in COULEURS.items():
            x = g[(g.d == d) & (g.solveur == s)].sort_values("n")
            ax.plot(x.n, x.tts_s, color=c, marker=MARQUES[s], ms=6, lw=2, label=NOMS[s])
        ax.set_xscale("log", base=2)
        ax.set_yscale("log")
        ax.set_xticks(sorted(g.n.unique()), sorted(g.n.unique()))
        ax.set_title(f"densité {str(d).replace('.', ',')}", loc="left")
        ax.set_xlabel("Taille n")
        style(ax)
    axes[0].set_ylabel("Temps pour réussir à 99 % (s)")
    axes[0].legend(frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(FIGURES / "comparatif_matrices.png", dpi=180)


def main():
    pd.set_option("display.width", 220, "display.max_columns", 30, "display.max_rows", 200)
    FIGURES.mkdir(parents=True, exist_ok=True)

    communes, mc = synthese(lire("communes"), ["n", "solveur"])
    matrices = lire("matrices")
    taille_densite, mm = synthese(matrices[matrices.critere != "w=0.5"], ["n", "d", "solveur"])
    correlation, _ = synthese(matrices[matrices.critere == "w=0.5"], ["rho", "solveur"])
    budget, _ = synthese(lire("budget"), ["n", "solveur", "reglages", "num_reads"])
    tests = pd.DataFrame(sum((tests_statistiques(mm, k) for k in
                              ("ecart_pct", "ecart_moyen_lectures_pct", "temps_s")), []))

    for nom, t in [("communes", communes), ("taille_densite", taille_densite),
                   ("correlation", correlation), ("budget", budget), ("tests", tests)]:
        t.to_csv(TABLEAUX / f"synthese_{nom}.csv", index=False, float_format="%.6g")
        print(f"\n=== {nom}\n{t.to_string(index=False, float_format=lambda v: f'{v:.4g}')}")

    figure_budget(budget)
    figure_matrices(taille_densite)


if __name__ == "__main__":
    main()
