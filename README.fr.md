# Préserver les bons diagnostics de plusieurs procédures en test séquentiel

[English](README.md) · **Français** · [Nederlands](README.nl.md) · [Tiếng Việt](README.vi.md)

Kim Phuc Tran · GEMTEX, ENSAIT, Université de Lille

Une équipe de maintenance souhaite adopter une procédure commune à plusieurs installations. Combien de bons diagnostics risque-t-elle de perdre si la pression et les vibrations n’ont jamais été mesurées ensemble ?

MIPST signifie Multi-Incumbent Protection in Sequential Testing. KNOW abrège le mot anglais knowledge et désigne ce que l’on sait de la dépendance entre les résultats des tests au moment de choisir la politique. Le logiciel s’appelle MIPST-KNOW.

[Laboratoire interactif](https://kimphuctran.github.io/MIPST-KNOW/?lang=fr) · [Code](https://github.com/kimphuctran/MIPST-KNOW) · [Résultats agrégés](study/results/)

## De quelles informations dispose-t-on au moment de choisir ?

Deux procédures se trompent chacune sur dix pompes sur cent. Si elles se trompent sur les mêmes pompes, le changement préserve tous les bons diagnostics. Si leurs erreurs portent sur des pompes différentes, dix bons diagnostics sont perdus. Les taux d’erreur pris séparément ne permettent pas de trancher.

Le service doit remplacer plusieurs procédures par une seule politique qui respecte le budget sur chaque parcours. Même si la loi de chaque paire de tests autorisée est connue, le recoupement des erreurs peut rester inconnu. Que coûte cette information manquante ?

Pour chaque procédure en place, le taux de nouvelles erreurs est la proportion, parmi tous les cas, de ceux que la procédure traite correctement et sur lesquels la nouvelle politique se trompe. Le taux maximal est le plus élevé de ces taux. Le taux sur l’union compte une seule fois chaque erreur de la nouvelle politique dès qu’au moins une procédure en place avait raison. La perte avec coût ajoute au taux d’erreur de classification le coût de l’information acquise.

Pour m procédures en place, le fait de choisir la politique avant de connaître la loi conjointe peut multiplier par m le plus petit taux maximal de nouvelles erreurs. Une famille de tests binaires atteint cette borne. Le programme linéaire utilise les feuilles de chaque procédure comme indices des tables locales. Le graphe peut ainsi rester indépendant de ses parcours.

Les trois expériences comparent les observations individuelles et par paires, réévaluent les politiques dans des conditions différentes et illustrent la borne en faisant varier le nombre de procédures.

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

[L’analyse du transfert](study/results/coverage.csv) révèle une inversion au régime de refroidissement 3 du système hydraulique. Le taux maximal de décisions correctes perdues atteint 19,39 % pour la règle combinée et 2,05 % pour la minimisation de la perte. La variation des proportions de classes ne suffit pas à expliquer cette inversion. Sur [les données de planification des capteurs de gaz](study/results/gas_threshold.csv), exiger aussi que la perte incluant les coûts n’augmente pas relève le seuil minimal estimé de 4,57 % à 5,76 %. La commande `python reproduce.py --all` reproduit les deux analyses.

## Explorer les expériences

- [Échelle de calcul](https://kimphuctran.github.io/MIPST-KNOW/?lang=fr#scale) compare l’information individuelle et l’information par paires sur des réseaux simulés de 15 à 60 tests binaires. Pour 60 tests, les observations par paires font passer la valeur optimale du taux maximal de 8,73 % à 2,72 %. Le programme à six contraintes compte 9 741 variables. Son efficacité dépend de la structure du réseau.
- [Simulation rétrospective](https://kimphuctran.github.io/MIPST-KNOW/?lang=fr#benchmark) compare onze politiques sur huit échantillons réservés à l’évaluation. Chaque politique peut consulter au plus deux panneaux de mesure d’un même groupe. Les prix, les groupes et le seuil de 5 % de l’objectif conjoint sont des choix expérimentaux. La méthode de référence sur données brutes dispose de mesures plus riches que les politiques qui reçoivent un seul bit par panneau.
- [Valeur de l’information](https://kimphuctran.github.io/MIPST-KNOW/?lang=fr#gap) montre comment la protection évolue lorsque le concepteur connaît la loi de dépendance avant de choisir sa politique. Dans la construction binaire à marges exactes, le rapport des taux au pire cas est égal au nombre de procédures en place. Le nombre de tests proposés et le budget augmentent avec ce nombre.

Le laboratoire fonctionne aussi hors ligne. Après avoir décompressé le dépôt, ouvrez `index.html`. Le navigateur lit les résultats agrégés fournis et évalue les formules sur votre appareil.

## Reproduire les résultats

Exécutez les commandes depuis la racine du dépôt avec Python 3.12. Les vérifications du code de l’interface utilisent Node.js 24. Laissez les assertions Python activées.

```sh
python -m pip install -r requirements.txt
python reproduce.py
node test-lab.js
```

Les vérifications par défaut utilisent les tableaux fournis. Elles portent sur 42 configurations de la construction binaire, 72 comparaisons indépendantes de programmes linéaires (PL), 16 simulations sur des réseaux structurés et 154 lignes de résultats applicatifs, échantillons de planification compris.

| Commande | Opérations |
|---|---|
| `python reproduce.py --synthetic` | Recalcule les exemples analytiques, les jeux finis, les comparaisons de tables locales et l’étude de la taille des problèmes. |
| `python reproduce.py --all` | Prépare également les deux archives UCI, ajuste les politiques, les applique aux données, puis régénère le graphique de comparaison et les données de l’interface. |
| `python build_web.py` | Actualise `lab-data.js` à partir des fichiers CSV disponibles sans réajuster les modèles. |

L’exécution complète écrase les résultats générés précédemment. Pour réutiliser les archives UCI, placez les fichiers originaux dans `inputs/` sous les noms `gas.zip` et `hyd.zip`, ou ajoutez `--inputs /path/to/folder` à l’option `--all`. Le programme télécharge les archives manquantes. Le [script de préparation](study/prepare.py) vérifie les empreintes SHA-256 des deux fichiers. Les temps de calcul varient selon la machine. En cas d’égalité entre solutions optimales, les solveurs peuvent retenir des politiques différentes.

## Méthodes et vérifications

[Le solveur local](study/pool.py) représente la loi conjointe adverse par des tables portant sur des ensembles de tests qui se recoupent. Chaque table est indexée par une feuille de l’arbre de décision d’une procédure en place. La concordance des distributions sur les coordonnées communes permet de réunir ces tables en une loi globale. Toute stratégie fondée sur un arbre de décision admissible est autorisée, y compris les choix aléatoires. La formulation est exacte pour les contraintes spécifiées. Lorsque de nombreux tests sont accessibles ensemble ou que les paires mesurées forment un réseau dense, l’espace nécessaire peut encore croître de façon exponentielle.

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

Le [code de l’étude comparative](study/benchmark.py) précise les partitions, les graines aléatoires, la sélection des procédures en place et la définition des méthodes de référence. Le dépôt fournit des résultats agrégés. Les conditions d’utilisation d’origine restent applicables aux jeux de données.
