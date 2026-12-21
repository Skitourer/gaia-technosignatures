# Pré-enregistrement

!!! note "Version 4, datée du 20 décembre 2026"
    Figée avec la release 0.14.0 (tag `dyson-swarm-search-v0.14.0`) et archivée sur Zenodo
    ([10.5281/zenodo.25449910](https://doi.org/10.5281/zenodo.25449910)), avant le téléchargement
    de toute courbe de lumière DR4 d'un candidat. Remplace le second critère d'injection et récupération, qui a échoué sur les étoiles
    témoins du candidat A le 18 décembre 2026 (release 0.11.0), avant le téléchargement de
    toute courbe de lumière DR4 d'un candidat. Statistiques, seuils, échantillon témoin et
    règle de décision pour les candidats ne changent pas. La version 3, datée du
    17 décembre 2026, a révisé deux tests des témoins positifs qui avaient échoué avec la
    release 0.10.1. La version 2 a été figée le 2 décembre 2026 avec la release 0.7.1 (tag
    `dyson-swarm-search-v0.7.1`) et archivée sur Zenodo
    ([10.5281/zenodo.24754339](https://doi.org/10.5281/zenodo.24754339)) ; la version 1
    avec la release 0.4.0 le même jour. Les changements sont listés à la fin. Seule une
    nouvelle version datée peut modifier ce document, et l'analyse indique quelle version
    elle a suivie.

**Version** : 4 · **Code** : release 0.14.0, la première qui l'implémente · **Données** :
photométrie par époque de Gaia DR4, AllWISE.

## Aveugle

1. Aucune courbe de lumière DR4 d'un candidat (A à J) n'est téléchargée avant que ce
   document soit figé.
2. Les adaptations propres à DR4 (noms de colonnes, indicateurs de qualité du produit de
   photométrie par époque) sont faites et testées sur les étoiles témoins seulement, puis le
   code est tagué à nouveau.
3. Les candidats sont notés une seule fois, avec le code figé, et le résultat est publié
   quel qu'il soit.

## Cibles

Les dix candidats de `candidates.py`, avec les source_id Gaia DR3 de Suazo et al. 2024
(MNRAS 531, 695, table 5) et de Ren et al. 2026 (arXiv:2607.03619). Leurs source_id DR4
sont vérifiés d'abord ; une source fusionnée ou scindée est signalée et non notée. Les
candidats dont l'excès infrarouge est confirmé ou fortement soupçonné de venir d'une source
d'arrière-plan (B, C et G d'après Ren et al. 2026 ; D et E d'après les observations JWST de
Zackrisson et al. 2026, arXiv:2607.09460) sont notés mais tenus hors des conclusions
statistiques : ils servent de références de variabilité à l'explication infrarouge connue.

## Courbes de lumière

- Les transits marqués `rejected_by_photometry`, sans flux fini positif, ou auxquels
  manque l'une des bandes G, BP et RP sont écartés.
- Une courbe de lumière doit compter au moins 10 transits ; les plus courtes sont signalées
  comme non notées.

## Statistiques

Les cinq statistiques de `variability.py`, inchangées :

| Statistique | Définition | Sens « essaim » |
|---|---|---|
| Variance d'excès normalisée | Nandra et al. 1997 (ApJ 476, 70), bande G | élevée |
| Asymétrie d'assombrissement | coefficient d'asymétrie de Bowley du flux G | basse (négative) |
| Fraction de creux | fraction des époques G plus faibles que la médiane de 3 sigmas robustes | élevée |
| Pente de couleur des creux | assombrissement BP sur RP en magnitudes, ajusté par l'origine | proche de 1 |
| Puissance de périodicité | plus haute puissance de Lomb-Scargle jusqu'à 12 par jour | basse |

## Échantillon témoin

Pour chaque candidat, jusqu'à 1 000 étoiles tirées au hasard (`random_index`) parmi celles
qui :

- passent la sélection des candidats : parallaxe ≥ 1000/300 mas, parallaxe sur erreur
  > 10, RUWE ≤ 1,4 (Suazo et al. 2024) ;
- correspondent au candidat à ±0,5 mag en G, ±0,2 mag en BP−RP, ±20 % en nombre de
  transits G, ±5° en latitude écliptique et ±1σ en facteur d'excès de flux BP/RP corrigé
  (Riello et al. 2021, A&A 649, A3, éq. 9 et 21) ;
- n'ont pas d'excès en W3 ou W4 au-delà de 3 sigmas robustes, sont ponctuelles dans
  AllWISE et sans indicateur d'artefact dans une bande détectée.

Un candidat ayant moins de 500 étoiles témoins avec courbe de lumière est signalé mais non
testé : en deçà, la plus petite p-valeur possible, 1/(N + 1), ne peut atteindre
α/5 = 0,002.

## Règle de décision

Implémentée dans `verdict.py` ; la commande `control` affiche le verdict.

- **Par statistique** : p-valeur empirique (k + 1)/(N + 1) face à l'échantillon témoin,
  dans le sens « essaim » (Davison & Hinkley 1997).
- **Variable** : au moins une statistique de p ≤ α/5, α = 0,01 par candidat (Bonferroni
  sur les cinq statistiques). La même règle fixe les efficacités d'injection.
- **Assombrissement gris** : variable et, en même temps, asymétrie d'assombrissement et
  fraction de creux de p ≤ 0,05, puissance de périodicité de p > 0,05 dans le sens
  périodique (pas plus périodique que 95 % des témoins) et pente de couleur des creux
  grise.
- **Pente de couleur grise** : l'intervalle bootstrap percentile à 95 % de la pente
  (1 000 rééchantillonnages des transits, graine fixe) contient 1, la valeur d'éléments
  opaques, et reste sous 1,7, la valeur de la poussière interstellaire
  (A_BP/A_RP = 1,002/0,589, Wang & Chen 2019, ApJ 877, 116). Aucun seuil publié ne définit
  de bande grise ; l'intervalle l'adapte au bruit de chaque courbe de lumière.
- **Interprétation** : un assombrissement gris est ce que causerait un essaim, mais une
  poussière de grains de plus d'un micron environ assombrit aussi de façon presque grise
  (Bredall et al. 2020, MNRAS 496, 3257). Le verdict exclut les petits grains, comme ceux
  qui rougissent les creux de l'étoile de Boyajian (Boyajian et al. 2018, ApJL 853, L8),
  pas la poussière en soi.
- **Entre candidats** : cinq candidats viables (A, F, H, I, J) sont testés, donc la
  probabilité qu'un seul passe par hasard vaut au plus 5 × 0,01 = 0,05 ; l'article cite ce
  chiffre.
- **Classement** pour le suivi : assombrissements gris d'abord, puis variables, chacun par
  plus petite p-valeur.
- **Robustesse** : l'échantillon témoin est retiré avec toutes les tolérances divisées et
  multipliées par deux (`--tolerance-scale 0.5` et `2`). Un verdict qui change à l'une de
  ces échelles est déclaré non robuste.

## Critères de réussite des étapes de validation

Ils sont fixés avant de regarder les données correspondantes (plan de recherche).

- **Témoins positifs** (variables DR3, jusqu'à 100 par classe) : chacun des quatre ordres
  prédits par `positive_controls.py` tient dans au moins 95 % de 1 000 rééchantillonnages
  bootstrap de chaque classe. Les ordres comparent les médianes des classes, sauf la
  fraction de creux, comparée par les moyennes des classes (voir les changements depuis la
  version 2). L'étoile de Boyajian, si Gaia a publié sa
  photométrie par époque, doit échouer au test de gris (creux de poussière chromatiques,
  Boyajian et al. 2018). Son échantillon témoin DR3 n'a pas de photométrie par époque, donc
  seul le test de couleur s'applique.
- **Témoins négatifs** : chaque étoile témoin est testée à son tour face aux autres ; la
  fraction trouvée variable ne doit pas dépasser α plus trois écarts-types binomiaux.
- **Injection et récupération** : `injection-recovery` vérifie les deux critères sur les
  graines `--seed` et `--seed + 1`.
    1. En tout point de la grille, les efficacités des deux graines diffèrent d'au plus
       0,05.
    2. L'injection suit son modèle. En tout point de la grille et pour les deux graines,
       l'essaim est injecté dans une courbe de lumière constante et sans bruit, aux dates
       de transit de chaque étoile témoin. Sur l'ensemble des étoiles témoins, la moyenne
       de la fraction transmise doit valoir e^−γ, et la moyenne de la variance
       d'échantillon (ddof = 1) de la fraction transmise, divisée par e^−2γ, doit valoir
       e^(γ·min(a, 1)) − 1, où *a* est l'aire d'un élément sur l'aire du disque (plafonnée
       à 1, comme dans le modèle d'injection). Ce sont les moments poissoniens de la
       transmission (1 − a)^N, N de moyenne γ/a. Chaque test réussit quand la moyenne
       mesurée s'écarte de la valeur attendue d'au plus 5 % de cette valeur plus 4 erreurs
       standard de la moyenne sur les étoiles témoins. La tolérance est un choix de
       conception, calibré sur des dates de transit synthétiques de type Gaia seulement
       (graines fixes 20261220 et 20261221, 1 000 étoiles, environ 42 transits par paires
       espacées de 106,5 minutes) : les transits plus proches qu'une durée de passage y
       abaissent la variance jusqu'à 3,6 %, et les creux rares des plus grands éléments
       fluctuent dans l'erreur standard. Ce critère vérifie que le code d'injection est
       juste ; il ne dit rien de la sensibilité des statistiques.

Un critère non rempli arrête l'analyse jusqu'à la révision de la méthode, dans une nouvelle
version datée de ce document.

## Résultats et limites supérieures

- Pour un candidat non trouvé variable, un essaim (γ, taille d'élément) est exclu quand
  l'efficacité d'injection sur ses étoiles témoins vaut au moins 0,95 : un tel essaim aurait
  été manqué avec une probabilité d'au plus 5 %. Orbite par défaut : 0,1 ua autour d'une
  étoile de 0,3 R☉ et 0,3 M☉ ; l'article donne aussi 1 ua.
- La carte d'efficacité est rapportée telle que mesurée, case par case ; elle n'a pas à
  croître avec la fraction de couverture. Sur les étoiles témoins du candidat A, elle ne
  croît pas : des éléments d'environ un dixième du disque (a = 0,1) sont détectés à
  γ = 0,03 et γ = 0,3 mais presque pas vers γ ≈ 0,1. Cette zone aveugle est une limite des
  statistiques, rapportée dans l'article (voir les changements depuis la version 3).
- Un candidat à assombrissement gris est annoncé comme « essaim ou gros grains de
  poussière », seulement comme cible de photométrie indépendante (TESS ou au sol) et de
  spectroscopie en infrarouge moyen, jamais comme une détection.

## Changements depuis la version 3

Le changement a été fait après le test d'injection sur les étoiles témoins du candidat A
du 18 décembre 2026, exécuté avec la release 0.11.0 (996 courbes de lumière témoins ;
4 avaient moins de 10 transits). Il est a posteriori. L'article rapporte l'exécution
échouée, ses fichiers de résultats (`injection-recovery-20261218T171808735646Z.csv` et
`injection-recovery-criteria-20261218T171808737408Z.csv`) et cette révision.

- **Résultat** : le critère des graines a réussi (plus grande différence 0,04). Le critère
  « l'efficacité ne baisse pas quand la fraction de couverture augmente » a échoué (plus
  grande baisse 0,69). Avec des éléments d'un dixième du disque (a = 0,1), l'efficacité
  valait 0,76 à γ = 0,03, 0,07 à γ = 0,1 et 0,96 à γ = 0,3. Les autres colonnes étaient
  presque monotones.
- **Cause** : une vraie zone aveugle des statistiques, pas une erreur de code. À γ = 0,1
  et a = 0,1, environ un élément est devant l'étoile en moyenne. La médiane se place alors
  sur le niveau assombri et le sigma robuste grandit, si bien que la fraction de creux et
  l'asymétrie d'assombrissement perdent leur signal. La variance d'excès normalisée
  (médiane 0,0098) reste juste sous le quantile à 99,8 % des témoins non injectés
  (0,0105). À γ = 0,03, les creux sont assez rares pour ressortir de la médiane ;
  à γ = 0,3, la variance d'excès les détecte. La monotonie supposait qu'une couverture plus
  grande facilite toujours la détection, ce qui ne tient pas pour des statistiques fondées
  sur la médiane.
- **Statistique essayée puis abandonnée** : une « fraction d'affaiblissement » (fraction
  des époques plus faibles que le 90e centile du flux G de 3 erreurs de flux publiées) a
  été essayée sur les étoiles témoins de A et n'a pas corrigé la baisse (toujours 0,69).
  Les erreurs G par transit de DR4 sont environ 2,7 fois plus petites que la dispersion
  réelle de ces étoiles (erreur relative médiane 0,26 %, dispersion robuste 0,69 %), si
  bien que les étoiles calmes ont déjà une fraction d'affaiblissement d'environ 0,5. Elle
  n'a pas été adoptée ; les cinq statistiques ne changent pas.
- **Révision** : le critère de monotonie est remplacé par une vérification directe de
  l'injection face aux moments analytiques de son modèle (critère 2 ci-dessus), et la zone
  aveugle est rapportée comme une limite des limites supérieures. La variance d'excès
  normalisée elle-même ne sert pas à cette vérification : sur des injections sans bruit,
  elle est biaisée jusqu'à +8 % pour des éléments d'un disque ou plus, car elle divise par
  la moyenne de l'échantillon.
- **Indépendance** : les étoiles témoins du candidat A n'ont pas servi à fixer la
  tolérance, mais le nouveau critère a été écrit après que leur résultat était connu ;
  elles n'en sont donc pas un test indépendant. Les candidats F, H, I et J le sont.

## Changements depuis la version 2

Les deux changements ont été faits après l'exécution des témoins positifs du 17 décembre
2026 avec la release 0.10.1 (95 binaires à éclipses, 100 étoiles à taches en rotation,
99 objets stellaires jeunes) : trois ordres ont réussi et deux ont échoué. Ils sont donc
a posteriori : les deux tests révisés valident moins la méthode que les trois qui ont
réussi tels qu'enregistrés, et l'article rapporte l'exécution échouée, son fichier de
résultats et cette révision.

- **« Les éclipses assombrissent plus d'époques que la modulation par taches »** (échec,
  support bootstrap 0,098) : les médianes de la fraction de creux valaient 0 dans les deux
  classes. Avec une quarantaine de transits épars, la plupart des binaires à éclipses ne
  sont jamais observées en éclipse (57 % n'ont aucun creux), donc la médiane d'une
  fraction presque toujours nulle ne peut pas ordonner les classes. Le test compare
  désormais les moyennes des classes, qui gardent les creux que la médiane écarte (0,057
  pour les binaires à éclipses, 0,010 pour les étoiles à taches dans l'exécution échouée).
  La fraction de creux elle-même ne change pas.
- **« Les objets stellaires jeunes sont moins périodiques que les étoiles à taches »**
  (échec, support bootstrap 0,000) : retiré. La plus haute puissance de Lomb-Scargle
  mesure à quel point une période ressort du bruit avec un échantillonnage donné, pas
  seulement à quel point l'étoile est périodique. Les étoiles à taches de DR3 ont de
  faibles amplitudes et plus de transits (médiane d'environ 65, contre environ 42), et la
  plus haute puissance d'un périodogramme augmente quand il y a moins de points ; comparer
  des classes aux échantillonnages et amplitudes si différents ne teste donc pas la
  périodicité. Le test face aux binaires à éclipses, d'échantillonnage semblable, est
  gardé et a réussi. Ce biais ne touche pas les candidats, dont les étoiles témoins sont
  appariées en magnitude et en nombre de transits.

## Changements depuis la version 1

- **Cibles** : les candidats D et E rejoignent B, C et G hors des conclusions
  statistiques. L'imagerie et la spectroscopie JWST/MIRI attribuent leur excès en
  infrarouge moyen à des galaxies d'arrière-plan à moins d'environ 1″ (Zackrisson et al.
  2026, Project Hephaistos IV, arXiv:2607.09460). Cet article est paru en juillet 2026,
  avant la version 1, mais avait été manqué ; la [revue de littérature](literature-review.md)
  l'a trouvé.
- **Entre candidats** : cinq candidats viables au lieu de sept, d'où 0,05 au lieu de 0,07.
- Rien d'autre ne change : statistiques, seuils, échantillon témoin, règle de décision et
  critères de réussite sont ceux de la version 1. Depuis la version 1, le code suit aussi
  le modèle de données de Gaia DR4 (identifiants, AllWISE via DR3, structure de la
  photométrie par époque), comme le prévoit le point 2 de la section Aveugle.
