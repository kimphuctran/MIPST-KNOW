# Préserver les bons diagnostics de plusieurs procédures en test séquentiel

[English](README.md) · Français · [Nederlands](README.nl.md) · [Tiếng Việt](README.vi.md)

*Protecting multiple incumbent procedures in sequential testing under dependence uncertainty*

[Kim Phuc Tran](https://orcid.org/0000-0002-6005-1497)  
GEMTEX, ENSAIT, Université de Lille, France  
International Research Institute for Artificial Intelligence and Data Science (IAD), Dong A University, Da Nang, Vietnam

Manuscrit © 2026 Kim Phuc Tran · [Référence](CITATION.cff) · [Ressources de recherche `76592d4`](https://github.com/kimphuctran/MIPST-KNOW/tree/76592d48f85d8db4aef7e0d556c365355505f3d5)

Une équipe de maintenance souhaite adopter une procédure commune à plusieurs installations. Combien de bons diagnostics risque-t-elle de perdre si la pression et les vibrations n’ont jamais été mesurées ensemble ?

Le problème porte le nom de Multi-Incumbent Protection in Sequential Testing (MIPST). KNOW abrège le mot anglais knowledge et désigne ce que l’on sait de la dépendance entre les résultats des tests au moment de choisir la politique. Le logiciel s’appelle MIPST-KNOW.

[Laboratoire interactif](https://kimphuctran.github.io/MIPST-KNOW/?lang=fr) · [Résultats](https://kimphuctran.github.io/MIPST-KNOW/?lang=fr#results) · [Guide de reproduction](REPLICATION.md) · [Archive de reproduction](downloads/MIPST_COR_Replication.zip)

## De quelles informations dispose-t-on au moment de choisir ?

Deux procédures se trompent chacune sur dix pompes sur cent. Si elles se trompent sur les mêmes pompes, le changement préserve tous les bons diagnostics. Si leurs erreurs portent sur des pompes différentes, dix bons diagnostics sont perdus. Les taux d’erreur pris séparément ne permettent pas de trancher.

Le service doit remplacer plusieurs procédures par une seule politique qui respecte le budget sur chaque parcours. Même si la loi de chaque paire de tests autorisée est connue, le recoupement des erreurs peut rester inconnu. Que coûte cette information manquante ?

Pour chaque procédure en place, le taux de nouvelles erreurs est la proportion, parmi tous les cas, de ceux que la procédure traite correctement et sur lesquels la nouvelle politique se trompe. Le taux maximal est le plus élevé de ces taux. Le taux sur l’union compte une seule fois chaque erreur de la nouvelle politique dès qu’au moins une procédure en place avait raison. La perte avec coût ajoute au taux d’erreur de classification le coût de l’information acquise.

Pour *m* procédures, [choisir une politique avant de connaître la loi conjointe](https://kimphuctran.github.io/MIPST-KNOW/?lang=fr#gap) peut multiplier par *m* le plus petit taux maximal de nouvelles erreurs. Cette borne est atteinte avec trois classes, des marges binaires exactes et des [ensembles de tests disjoints](study/results/disjoint_rows.csv), même lorsque la part des tests que le budget permet d’acheter tend vers zéro. Un [exemple limité à deux achats](study/results/grouped_parity.csv) donne un rapport de 7/6 alors que chaque paire autorisée a été mesurée.

## Explorer les expériences

Sur [le réseau de 60 tests](https://kimphuctran.github.io/MIPST-KNOW/?lang=fr#scale), la mesure des paires ramène le taux maximal optimal de 8,73 % à 2,72 %. Avec six contraintes et des données par paires, [deux réductions exactes](study/results/price_blocks.csv) font passer le programme linéaire de 9 741 à 4 685 colonnes. Le temps total médian sur cinq exécutions passe de 1,632 à 0,355 seconde. Dans le cas à dix classes, la seconde réduction diminue le nombre de colonnes mais augmente le nombre de coefficients non nuls.

Pour [évaluer les politiques](https://kimphuctran.github.io/MIPST-KNOW/?lang=fr#benchmark), chaque procédure de référence impose deux conditions. Le taux de nouvelles erreurs doit rester inférieur ou égal à 5 % et la perte incluant les coûts ne doit pas augmenter. Chaque politique peut demander au plus deux tests dans un même groupe. [Les deux méthodes](study/results/paired_design.csv) appliquent les six mêmes contraintes. Sur huit échantillons d’évaluation, le taux maximal moyen atteint 8,07 % avec la planification robuste et 9,54 % avec la loi conjointe empirique. Les six conditions sont remplies sur trois et deux échantillons respectivement. Les lots de gaz partagent une politique et les rotations hydrauliques réutilisent des observations.

La minimisation de la seule perte incluant les coûts donne un taux maximal moyen de 20,34 %. La politique robuste perd moins de bons diagnostics sur sept échantillons. Cinq de ces écarts persistent pour [toutes les solutions à moins de 10⁻⁸ de leur optimum](study/TIES.md). La méthode utilisant les mesures brutes obtient la plus faible perte moyenne incluant les coûts.

[L’analyse du transfert](study/results/coverage.csv) révèle une inversion au régime de refroidissement 3 du système hydraulique. Le taux maximal de décisions correctes perdues atteint 19,39 % pour la règle combinée et 2,05 % pour la minimisation de la perte. La variation des proportions de classes ne suffit pas à expliquer cette inversion. Sur [les données de planification des capteurs de gaz](study/results/gas_threshold.csv), exiger aussi que la perte incluant les coûts n’augmente pas relève le seuil minimal estimé de 4,57 % à 5,76 %. La commande `python reproduce.py --all` reproduit les deux analyses.

Pour [l’accès ordonné aux données de tricotage](study/results/textile_check.csv), les six conditions sont réalisables en juillet avec les fréquences exactes par paires. Lorsque des intervalles simultanés tiennent compte de l’incertitude d’échantillonnage, elles cessent de l’être. Au seuil de 5 %, la politique calculée avec les paires exactes donne un taux maximal de 3,46 % en août et de 5,90 % sur le sous-ensemble des nouveaux lots.

Le laboratoire compare 12 politiques. L’[archive de reproduction](downloads/MIPST_COR_Replication.zip) contient les 28 tableaux de l’étude, dont la comparaison des deux méthodes de planification. Pour le site, [un script complémentaire](study/empirical_replay.py) ajoute aux 11 politiques du tableau initial les [résultats par procédure de référence pour la politique fondée sur la loi conjointe empirique](study/results/empirical_replay.csv).

Le laboratoire fonctionne aussi hors ligne. Après avoir décompressé le dépôt, ouvrez `index.html`. Le navigateur lit les résultats agrégés fournis et évalue les formules sur votre appareil.

## Reproduire les résultats

Exécutez les commandes depuis la racine du dépôt avec Python 3.12. Les vérifications du code de l’interface utilisent Node.js 24. Laissez les assertions Python activées.

```sh
python -m pip install -r requirements.txt
python reproduce.py
node test-lab.js
```

Les vérifications par défaut utilisent les résultats fournis et fonctionnent hors ligne. Le [guide de reproduction](REPLICATION.md) relie les 28 fichiers CSV aux programmes qui les produisent.

| Commande | Opérations |
|---|---|
| `python reproduce.py --synthetic` | Recalcule les exemples analytiques, les jeux finis, les comparaisons de tables locales et l’étude de la taille des problèmes. |
| `python reproduce.py --stress` | Vérifie 24 petits problèmes avec les quatre combinaisons des deux réductions. |
| `python reproduce.py --plots` | Régénère les deux figures à partir des tableaux fournis. |
| `python reproduce.py --all` | Recalcule les tableaux de l’étude, vérifie les résultats et régénère les figures. |
| `python build_web.py` | Actualise les données de l’interface à partir des tableaux existants. |

L’exécution complète écrase les résultats générés précédemment. Pour réutiliser les archives UCI, placez les fichiers originaux dans `inputs/` sous les noms `gas.zip` et `hyd.zip`, ou ajoutez `--inputs /path/to/folder` à l’option `--all`. Le programme télécharge les archives manquantes. Le [script de préparation](study/prepare.py) vérifie les empreintes SHA-256 des deux fichiers. Les temps de calcul varient selon la machine. En cas d’égalité entre solutions optimales, les solveurs peuvent retenir des politiques différentes.

## Méthodes et vérifications

Le [solveur](study/pool.py) indexe les tables locales par feuille de chaque procédure. Si les tests de chaque chemin vers une feuille sont réunis dans un même sac de la décomposition arborescente, on peut supprimer cet indice pour comparer les pertes. Pour les nouvelles erreurs, un bit suffit pour indiquer si la procédure avait raison. [Le code](study/COMPACT.md) retient la représentation la plus petite pour ce calcul. Un graphe dense peut encore exiger un espace exponentiel.

- [Les contrôles sur de petites instances](study/results/pool_checks.csv) comparent la solution locale à celle d’un PL indépendant qui représente tous les résultats possibles. [Les mesures de complexité](study/results/pool_scale.csv) comprennent la largeur arborescente, les dimensions, les temps de calcul et les résidus obtenus après une nouvelle optimisation de la loi adverse pour la politique calculée.
- [Les exemples binaires](study/results/exact_binary.csv) distinguent les bornes obtenues par construction des bornes analytiques. Lorsque les intervalles des probabilités marginales ont une largeur positive, ces bornes peuvent différer.
- [Les résultats de la simulation rétrospective](study/results/benchmark.csv) indiquent le taux maximal de nouvelles erreurs (`H`), ses trois composantes, le taux sur l’union, l’erreur de classification, le nombre moyen de tests et la perte avec coût (`J`). Un `gap` négatif indique que la politique candidate a une perte inférieure à celle de la meilleure procédure en place. Pour les politiques robustes, `worst_fit` est la valeur optimale sur l’ensemble d’incertitude de la planification. Pour l’objectif conjoint, une valeur nulle ou négative signifie que l’on peut satisfaire toutes les exigences du modèle.

Les contraintes de planification s’appliquent à l’ensemble de distributions spécifié. Elles ne garantissent pas la performance sur des observations futures. Par exemple, pour les capteurs de gaz, la politique de protection conjointe présente un taux maximal de nouvelles erreurs de 3,45 % en planification et de 5,92 % sur le lot 10 réservé à l’évaluation.

## Données

| Source | Mesures et évaluation |
|---|---|
| [UCI Gas Sensor Array Drift](https://archive.ics.uci.edu/dataset/224/gas+sensor+array+drift+dataset) | 16 capteurs. Les lots 1 à 6 servent à l’apprentissage et le lot 7 fournit les fréquences de planification. Les lots 8 à 10 sont évalués séparément. |
| [UCI Condition Monitoring of Hydraulic Systems](https://archive.ics.uci.edu/dataset/447/condition+monitoring+of+hydraulic+systems) | 14 canaux de mesure. La cible est la fuite interne de la pompe. Les conditions de refroidissement 3, 20 et 100 servent à tour de rôle à l’apprentissage, à la planification et à l’évaluation. |
| [Digits](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html) et [Wine](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_wine.html) de scikit-learn | Respectivement 16 zones d’image et 13 caractéristiques chimiques. Un découpage stratifié affecte environ 50 % des données à l’apprentissage, 25 % à la planification et 25 % à l’évaluation. |
| [Knitting-dataset](https://doi.org/10.17632/vs2vjzkw5h.1) · [TEX-KNOW](study/textile_data/README.md) | Quatre panneaux et 81 combinaisons de réponses. La planification utilise 3 868 observations de juillet. Parmi les 4 300 observations d’août, 1 168 proviennent de nouveaux lots. |

Le [code de l’étude comparative](study/benchmark.py) précise les partitions, les graines aléatoires, la sélection des procédures en place et la définition des méthodes de référence. Le dépôt fournit des résultats agrégés. Les conditions d’utilisation d’origine restent applicables aux jeux de données.

## La découverte de connaissances scientifiques avec HCLM

Je cherche à déterminer quelle observation pourrait réfuter une hypothèse et à quel moment les preuves justifient un changement de pratique. Avec Human-Centered Learning Mechanics (HCLM), les personnes responsables définissent les progrès attendus, les acquis à préserver et les conditions d’arrêt.

### Les questions que laisse ouvertes une prédiction

Un modèle boîte noire peut classer les résultats possibles. Une analyse de la contribution des variables peut éclairer ce classement. Ces éléments seuls ne disent pas si une mesure supplémentaire vaut son coût, quelles décisions correctes seraient perdues ni qui peut autoriser le changement.

### Comment je mets une proposition à l’épreuve

Avant d’examiner les résultats, préciser les hypothèses concurrentes, les essais possibles et la limite de risque. Comparer le prochain essai à l’arrêt. Consigner ce qui ferait changer la décision, puis laisser la personne responsable accepter, différer ou refuser la modification. La règle de décision reste vérifiable même si le prédicteur est opaque.

### Ce que montre cette étude

Cette étude porte sur la planification. La politique doit préserver les bonnes décisions de plusieurs procédures en choisissant des essais sous une limite budgétaire stricte. Sur les données hydrauliques, elle peut satisfaire les contraintes de planification et perdre davantage de bonnes décisions lorsque le régime de refroidissement change. Une vérification indépendante s’impose avant adoption.

### Prochaines pistes à évaluer

Le potentiel est particulièrement important lorsque le temps ou les matériaux sont rares. En maintenance prédictive, on pourrait choisir entre pression et vibration pour distinguer une fuite de pompe d’un changement de régime. En surveillance environnementale, un prélèvement de référence pourrait départager dérive du capteur et variation de la qualité de l’eau. Les deux pistes exigent des essais prospectifs et des coûts mesurés.

[Article sur HCLM](https://arxiv.org/abs/2605.22940) · [Interprétabilité et boîtes noires](https://arxiv.org/abs/1811.10154) · [Programme de recherche](https://sites.google.com/view/kim-phuc-tran)
