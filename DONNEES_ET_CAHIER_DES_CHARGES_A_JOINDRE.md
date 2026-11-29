# Données et cahier des charges à joindre au prompt

## Comment utiliser ce document

Joindre ce fichier à ChatGPT **en même temps que** `PROMPT_COMPLET_CREATION_PLANIFICATEUR.md`. Le prompt demande au modèle de construire l’application ; ce document lui fournit les règles métier et les données de départ.

### Instruction importante à ChatGPT

Traite les informations ci-dessous comme le cahier des charges faisant autorité. Les noms Prof1…Prof18 sont des données fictives pour tester l’application. **Ne modifie pas les jours, dates, horaires, niveaux ni chevauchements confirmés.** Conserve une fiche distincte par niveau, même lorsque plusieurs niveaux passent le même examen au même moment.

Les données peuvent être fournies à l’application dans un fichier JSON d’exemple importable. Elles ne doivent pas remplacer automatiquement les données réelles de l’établissement.

---

## 1. Contexte de l’établissement

- Application destinée à la planification des examens d’un collège.
- Langue de l’interface et de la documentation : français.
- Niveaux à gérer : **7ème, 8ème et 9ème**.
- Une classe produit deux groupes d’examen : **G1 et G2**.
- Un professeur est affecté à chaque groupe d’examen.
- Une salle du référentiel est attribuée à chaque groupe ; une même salle ne peut pas être utilisée par deux groupes dont les examens se chevauchent.
- Chaque salle possède une **capacité maximale** exprimée en élèves.
- Les données de l’établissement sont centralisées dans un JSON côté serveur, rechargé automatiquement au démarrage et mis à jour automatiquement après chaque modification autorisée.
- Un seul directeur possède le droit de modifier les données. L’authentification et les droits d’écriture doivent être contrôlés par le serveur, et non uniquement par l’interface.
- Aucun bouton manuel « Sauvegarder ». Les actions principales relatives aux fichiers sont **Importer JSON** et **Exporter JSON**.

## 2. Matières du référentiel

1. Arabe
2. Mathématiques
3. Anglais
4. Technique
5. Français
6. Sciences naturelles
7. Physique
8. Histoire
9. Géographie
10. Informatique
11. Éducation civique

## 3. Classes de test

Créer exactement les 16 classes suivantes, chacune dans son niveau :

| Identifiant | Niveau | Nom affiché |
|---|---|---|
| C7-01 | 7ème | 7ème 1 |
| C7-02 | 7ème | 7ème 2 |
| C7-03 | 7ème | 7ème 3 |
| C7-04 | 7ème | 7ème 4 |
| C7-05 | 7ème | 7ème 5 |
| C7-06 | 7ème | 7ème 6 |
| C7-07 | 7ème | 7ème 7 |
| C7-08 | 7ème | 7ème 8 |
| C8-01 | 8ème | 8ème 1 |
| C8-02 | 8ème | 8ème 2 |
| C8-03 | 8ème | 8ème 3 |
| C8-04 | 8ème | 8ème 4 |
| C8-05 | 8ème | 8ème 5 |
| C9-01 | 9ème | 9ème 1 |
| C9-02 | 9ème | 9ème 2 |
| C9-03 | 9ème | 9ème 3 |

Chaque classe a deux groupes : G1 et G2. Le système doit créer les tâches de surveillance correspondant aux classes du niveau de chaque examen.

## 4. Professeurs de test

Les enseignants fictifs ont chacun une matière et les classes qu’ils enseignent. Un conflit matière/classe est à signaler et à minimiser, mais ne doit pas empêcher automatiquement une affectation si aucune autre solution n’existe.

| ID | Nom | Matière enseignée | Classes enseignées |
|---|---|---|---|
| T-01 | Prof1 | Arabe | 7ème 1, 8ème 1 |
| T-02 | Prof2 | Arabe | 7ème 2, 9ème 1 |
| T-03 | Prof3 | Mathématiques | 7ème 3, 8ème 2 |
| T-04 | Prof4 | Mathématiques | 7ème 4, 9ème 2 |
| T-05 | Prof5 | Anglais | 7ème 5, 8ème 3 |
| T-06 | Prof6 | Anglais | 7ème 6, 9ème 3 |
| T-07 | Prof7 | Technique | 7ème 7, 8ème 4 |
| T-08 | Prof8 | Technique | 7ème 8, 9ème 1 |
| T-09 | Prof9 | Français | 8ème 5, 9ème 2 |
| T-10 | Prof10 | Sciences naturelles | 7ème 1, 9ème 3 |
| T-11 | Prof11 | Physique | 7ème 2, 8ème 1 |
| T-12 | Prof12 | Histoire | 7ème 3, 8ème 5 |
| T-13 | Prof13 | Géographie | 7ème 4, 9ème 1 |
| T-14 | Prof14 | Informatique | 7ème 5, 9ème 2 |
| T-15 | Prof15 | Éducation civique | 7ème 6, 8ème 2 |
| T-16 | Prof16 | Français | 7ème 7, 8ème 3 |
| T-17 | Prof17 | Sciences naturelles | 7ème 8, 8ème 4 |
| T-18 | Prof18 | Histoire | 7ème 1, 9ème 3 |

Il y a donc **18 professeurs**. Le nombre de surveillants requis lors des périodes maximales de chevauchement est de 16 groupes ; le jeu de test dispose de deux professeurs de plus que le nombre simultanément affecté. Les professeurs non affectés à la surveillance d’un groupe actif constituent le pool de remplaçants de la période.

## 5. Salles de test

Créer un référentiel de **16 salles**, toutes avec une capacité maximale de **30 élèves** :

| ID | Nom | Capacité maximale |
|---|---|---:|
| R-01 | Salle 01 | 30 |
| R-02 | Salle 02 | 30 |
| R-03 | Salle 03 | 30 |
| R-04 | Salle 04 | 30 |
| R-05 | Salle 05 | 30 |
| R-06 | Salle 06 | 30 |
| R-07 | Salle 07 | 30 |
| R-08 | Salle 08 | 30 |
| R-09 | Salle 09 | 30 |
| R-10 | Salle 10 | 30 |
| R-11 | Salle 11 | 30 |
| R-12 | Salle 12 | 30 |
| R-13 | Salle 13 | 30 |
| R-14 | Salle 14 | 30 |
| R-15 | Salle 15 | 30 |
| R-16 | Salle 16 | 30 |

Les salles doivent être proposées dans une liste de sélection lors de l’affectation aux groupes. Afficher la capacité dans le référentiel, la liste d’affectation, les résultats et le rapport Word.

**Donnée non fournie :** le nombre réel d’élèves par classe ou groupe. Ne pas prétendre qu’une salle de 30 places est suffisante pour un groupe tant que l’effectif correspondant n’est pas saisi. L’application peut prévoir un champ optionnel d’effectif futur, mais ne doit pas inventer ces nombres.

## 6. Calendrier confirmé des examens

Les dates sont confirmées : lundi 30 novembre au mercredi 2 décembre 2026. Les heures sont au format 24 heures.

### Lundi 30 novembre 2026 — Arabe

| Niveau | Matière | Début | Fin |
|---|---|---:|---:|
| 8ème | Arabe | 08:00 | 10:00 |
| 9ème | Arabe | 08:00 | 10:00 |
| 7ème | Arabe | 10:00 | 12:00 |

Les examens 8ème et 9ème se déroulent simultanément de 08:00 à 10:00. L’examen 7ème commence à 10:00, sans chevauchement avec les deux autres.

### Mardi 1er décembre 2026 — Mathématiques

| Niveau | Matière | Début | Fin |
|---|---|---:|---:|
| 9ème | Mathématiques | 08:00 | 10:00 |
| 8ème | Mathématiques | 08:00 | 09:00 |
| 7ème | Mathématiques | 10:00 | 11:00 |

**Chevauchement voulu à conserver :** 8ème et 9ème commencent tous deux à 08:00. Le 8ème se termine à 09:00 tandis que le 9ème continue jusqu’à 10:00. Le 7ème commence à 10:00 ; il ne chevauche donc pas la fin du 9ème.

Le pool de remplaçants doit être recalculé à 09:00, lorsque les surveillants du 8ème sont à nouveau disponibles, puis à 10:00, lorsque l’examen du 9ème se termine.

### Mercredi 2 décembre 2026 — Anglais et Technique

| Niveau | Matière | Début | Fin |
|---|---|---:|---:|
| 8ème | Anglais | 08:00 | 09:00 |
| 9ème | Anglais | 08:00 | 09:00 |
| 7ème | Anglais | 09:00 | 10:00 |
| 8ème | Technique | 10:00 | 11:00 |
| 9ème | Technique | 10:00 | 11:00 |
| 7ème | Technique | 11:00 | 12:00 |

Les niveaux 8ème et 9ème passent Anglais simultanément. Ils passent aussi Technique simultanément, mais sur un créneau distinct. Le 7ème passe après les autres niveaux pour chacune des deux matières.

### Nombre de fiches attendu

Créer **12 fiches** d’examen indépendantes : 3 le lundi, 3 le mardi et 6 le mercredi. Ne pas fusionner les fiches de niveaux simultanés. Les fiches doivent conserver leur date, niveau, matière, début et fin exactement comme ci-dessus.

## 7. Explication de la tâche algorithmique à réaliser

Pour chaque fiche d’examen :

1. sélectionner toutes les classes appartenant au niveau concerné ;
2. créer deux tâches de surveillance pour chaque classe, G1 puis G2 ;
3. affecter exactement un professeur à chaque tâche ;
4. associer une salle choisie dans le référentiel à chaque tâche ;
5. empêcher une double affectation simultanée du même professeur et d’une même salle ;
6. découper les périodes lorsqu’un examen commence ou se termine afin de calculer le pool de remplaçants par intervalle ;
7. équilibrer les heures de surveillance et de remplacement entre les 18 professeurs ;
8. réduire autant que possible les affectations où le professeur surveille sa propre matière ou une classe qu’il enseigne ;
9. afficher clairement les conflits qui restent au lieu de les cacher.

Les règles 3 à 6 doivent être traitées comme contraintes strictes, sauf la capacité par effectif tant qu’aucun effectif n’est fourni. Les conflits matière/classe sont des pénalités souples. L’équité doit être prioritaire sur la réduction des conflits.

## 8. Résultats que ChatGPT doit démontrer

L’application créée doit permettre de tester les cas suivants :

- l’import du jeu de données ajoute bien les 18 professeurs, 16 classes, 16 salles de capacité 30 et 12 fiches ;
- les fiches simultanées de niveaux 8ème et 9ème restent séparées ;
- le chevauchement du mardi est accepté et n’affecte jamais un professeur à deux groupes à la fois ;
- le pool de remplaçants est recalculé à 09:00 et 10:00 le mardi ;
- les réserves du mercredi sont correctement segmentées aux changements d’horaires ;
- la capacité de la salle choisie apparaît dans le résultat et le fichier Word ;
- une modification autorisée est écrite dans le JSON serveur et retrouvée après rechargement ;
- une écriture ou un import sans authentification directeur est rejeté par le serveur ;
- l’export puis l’import conservent les données sans perte.

Ne marque pas les examens comme dépourvus de conflits si le solveur en a conservé. Ne marque pas les salles comme conformes à l’effectif si aucun nombre d’élèves n’est fourni.
