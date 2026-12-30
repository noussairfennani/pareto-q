# Bilan des solveurs classiques

## Protocole expérimental

Quatre solveurs ont été comparés sur six instances mUBQP : quatre instances n = 18 (optimum
connu), une instance n = 128 et l'instance officielle MOCObench n = 1000 (meilleure valeur connue
tirée du front de référence). Q1 et Q2 sont optimisés séparément. Chaque essai utilise
100 lectures et chaque configuration est répétée avec 10 graines, soit 480 essais.

Le recuit simulé utilise 1 000 balayages et la recherche tabou un timeout de 20 ms par lecture
(dwave-samplers 1.9.0). Le choix de ces réglages est expliqué dans `reglages_comparatif.md`.
Script : `scripts/comparer_solveurs_classiques.py` ; résultats :
`tableaux/solveurs_classiques.csv`. Tous les essais ont tourné seuls sur la même machine.

## Résultats

| | n = 18 : optimum atteint | n = 128 : valeur moyenne Q1 / Q2 | n = 1000 : meilleure valeur connue atteinte | n = 1000 : temps moyen par appel |
|---|---:|---:|---:|---:|
| Aléatoire | 0/80 | 6 413 / 8 292 | 0/20 (écart ≈ 92 %) | 0,003 s |
| Descente locale | 80/80 | 29 286 / 32 481 | 0/20 (écart 0,23 % et 0,43 %) | 1,4 s |
| Recuit simulé | 79/80 | 29 310 / 32 481 | 18/20 (écart ≤ 0,003 %) | 34 s (Q1), 46 s (Q2) |
| Recherche tabou | 80/80 | 29 310 / 32 481 | 18/20 (écart ≤ 0,003 %) | 5,5 s (Q1), 7,8 s (Q2) |

Sur n = 18 et n = 128, le tabou est le plus lent (2,1 s par appel), car chaque lecture dure les
20 ms du timeout, alors que le recuit répond en 0,02 à 0,5 s. Sur n = 1000, c'est l'inverse :
à qualité égale, le tabou est environ 6 fois plus rapide que le recuit.

La descente locale renvoie le plus de solutions différentes (8 à 10 sur n = 18, 85 à 90 sur
n = 128), mais ce sont des optima locaux : elle n'atteint jamais la meilleure valeur sur
n = 1000. Le recuit et le tabou convergent vers peu de solutions sur les petites instances.

## Installation et utilisation

dwave-samplers s'installe avec pip sous Windows (169 s, 103 Mo, roues précompilées). Les deux
solveurs respectent l'interface commune. L'import de dwave est fait à la demande : le paquet
reste utilisable sans dwave-samplers, et les tests correspondants sont alors sautés. Les
22 tests pytest passent avec dwave-samplers.

## Conclusion

Le recuit simulé et la recherche tabou donnent la même qualité, nettement meilleure que la
descente locale sur la grande instance. Le tabou est plus coûteux sur les petites instances et
plus rapide sur la grande : la conclusion de la première version (« tabou plus coûteux ») venait
de l'absence d'essai sur n = 1000. La descente locale reste une bonne référence rapide.

Ces résultats dépendent des réglages : le temps du tabou est fixé par son timeout, et un timeout
de 5 ms suffit sur n = 128 mais pas sur n = 1000. La comparaison avec les solveurs inspirés du
quantique se fait avec `scripts/comparer_solveurs.py`.
