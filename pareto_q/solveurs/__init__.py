from .base import Resultat, Solveur
from .simples import DescenteLocale, SolveurAleatoire

# Les solveurs D-Wave sont importés à la demande : le paquet reste utilisable
# (instances, solveurs simples, tests) même si dwave-samplers n'est pas installé.
_PARESSEUX = {
    "RecuitSimule": ".dwave_sa",
    "RechercheTabou": ".dwave_tabou",
}


def __getattr__(nom):
    if nom in _PARESSEUX:
        from importlib import import_module
        return getattr(import_module(_PARESSEUX[nom], __name__), nom)
    raise AttributeError(f"module {__name__!r} has no attribute {nom!r}")


__all__ = [
    "Resultat",
    "Solveur",
    "DescenteLocale",
    "SolveurAleatoire",
    "RecuitSimule",
    "RechercheTabou",
]
