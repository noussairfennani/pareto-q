"""Télécharge des instances officielles mUBQP de MOCObench et leurs fronts de référence.

Source : https://sourceforge.net/projects/mocobench/  (Liefooghe, Verel)
- instances : trunk/mubqp/instances/mubqp_{rho}_2_{N}_{d}_0.dat
- fronts de référence : trunk/mubqp/set/2014_09_LVPH/mubqp_{rho}_2_{N}_{d}_0.ref
  (une ligne par point : f1 f2)

Les fichiers sont lourds (environ 10 Mo pour n = 1000) : ils ne sont pas mis sur Git,
chacun lance ce script chez soi. Ils sont convertis en .npz (plus légers et rapides à charger), puis les fichiers bruts sont supprimés.

Usage : python scripts/telecharger_instances_officielles.py
"""

import shutil
import sys
import urllib.request
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

from pareto_q import charger_dat, sauvegarder  # noqa: E402

BASE = "https://svn.code.sf.net/p/mocobench/code/trunk/mubqp"
# Instances choisies : 2 critères, d = 0.8, trois corrélations, deux tailles.
CHOIX = [(rho, n, 0.8) for n in (1000, 2000) for rho in ("-0.5", "0.0", "0.5")]


def telecharger(url: str, chemin: Path) -> bool:
    if chemin.exists():
        return True
    try:
        urllib.request.urlretrieve(url, chemin)
        return True
    except Exception as e:  # noqa: BLE001
        print(f"  échec : {url} ({e})")
        return False


def main():
    dossier = RACINE / "instances" / "officielles"
    dossier_brut = dossier / "dat"
    dossier_brut.mkdir(parents=True, exist_ok=True)

    for rho, n, d in CHOIX:
        nom = f"mubqp_{rho}_2_{n}_{d}_0"
        print(nom)
        dat, ref = dossier_brut / f"{nom}.dat", dossier_brut / f"{nom}.ref"
        if not telecharger(f"{BASE}/instances/{nom}.dat", dat):
            continue
        inst = charger_dat(dat)
        sauvegarder(inst, dossier)
        if telecharger(f"{BASE}/set/2014_09_LVPH/{nom}.ref", ref):
            F = np.loadtxt(ref, ndmin=2)
            np.savez_compressed(dossier / f"{nom}_reference.npz", F=F)
            print(f"  front de référence : {len(F)} points")

    # Les fichiers texte bruts sont lourds (environ 180 Mo) : on ne garde que les .npz.
    shutil.rmtree(dossier_brut, ignore_errors=True)


if __name__ == "__main__":
    main()
