# Bilan des solveurs classiques

## Protocole expérimental

Quatre solveurs ont été comparés sur cinq instances mUBQP, en optimisant séparément Q1 et Q2. Chaque expérience utilise 100 lectures et chaque configuration est répétée avec 10 graines, pour un total de 400 expériences.

Le recuit simulé utilise 1 000 balayages et la recherche tabou utilise un timeout de 20 ms. La bibliothèque dwave-samplers 1.9.0 a été utilisée.

## Résultats

Pour les instances de taille 18, la descente locale et la recherche tabou atteignent l'optimum dans 80 expériences sur 80. Le recuit simulé l'atteint dans 79 expériences sur 80.

Pour l'instance de taille 128, le recuit simulé et la recherche tabou obtiennent les mêmes meilleures valeurs, respectivement 29 310 pour Q1 et 32 481 pour Q2.

La descente locale présente un temps de calcul inférieur et une diversité supérieure à celle du recuit simulé et de la recherche tabou.

## Installation et utilisation

Les deux solveurs D-Wave ont été installés sous Windows avec pip. Leur intégration respecte l'interface commune du projet. Les 22 tests pytest passent, dont les 6 tests ajoutés pour les solveurs classiques.

## Conclusion

La descente locale constitue une bonne référence pour la suite des expériences. Le recuit simulé est un candidat intéressant lorsque la qualité des solutions est prioritaire. La recherche tabou présente un coût de calcul plus important avec les réglages utilisés.

Ces résultats restent limités aux instances et aux paramètres testés. L'optimum de l'instance de taille 128 n'est pas connu et la taille maximale supportée reste à étudier.