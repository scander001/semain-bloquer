# Planificateur des examens du collège

## 1. Objet du projet

Cette application aide la direction à préparer les examens du collège et à produire des propositions d’affectation des professeurs surveillants. Elle rassemble dans un même outil les matières, les professeurs, les classes, le calendrier, les salles et les résultats du calcul.

L’application est conçue pour les niveaux de 7ème, 8ème et 9ème. Chaque classe est divisée en deux groupes d’examen — G1 et G2 — qui reçoivent chacun une salle et un professeur surveillant pour les examens concernés.

## 2. Fonctions principales

- **Professeurs** : enregistrement du nom, des matières enseignées et des classes enseignées.
- **Classes** : classement par niveau ; chaque classe produit deux groupes d’examen.
- **Calendrier** : fiches d’examen avec date, niveau, matière et heures de début et de fin. Les fiches restent distinctes par niveau, y compris quand des examens ont lieu simultanément.
- **Salles** : référentiel de salles avec capacité maximale ; sélection d’une salle pour chaque groupe. L’interface évite d’affecter la même salle à deux groupes dont les examens se chevauchent.
- **Affectations** : calcul des surveillants, des remplaçants par période, des conflits matière/classe et des statistiques horaires.
- **Rapport** : génération d’un document Word avec les affectations, les salles et capacités, les périodes de remplacement et les statistiques.
- **Import et export JSON** : import d’une sauvegarde existante et export d’une copie transférable ou de secours.

## 3. Enregistrement des données et accès

L’interface est une page HTML/JavaScript (`index.html`) et le serveur Python (`app.py`) fournit les API du solveur, du rapport et du stockage central.

Après configuration du mot de passe directeur sur le serveur, les modifications de l’application sont sauvegardées automatiquement dans **`data/current_state.json`**. À son ouverture, l’application charge les données centrales : plusieurs navigateurs peuvent ainsi retrouver le même travail après actualisation. Il n’y a pas de bouton de sauvegarde manuelle. L’import et l’export JSON restent des opérations distinctes.

Le mot de passe ne doit pas être inscrit dans le code ni dans le fichier des données : il est fourni au serveur par la variable d’environnement **`EXAM_ADMIN_PASSWORD`**. Sans cette configuration, l’application est en lecture seule. Le fichier central n’est créé qu’à la première sauvegarde réussie. Le serveur doit disposer d’un stockage persistant ; en production, l’accès doit être protégé par HTTPS.

Le contrôle actuel limite les **modifications et imports** aux personnes disposant du mot de passe directeur. La consultation et l’export ne sont pas réservés au directeur par cette seule protection. Pour des données qui ne doivent pas être visibles par d’autres visiteurs, il faut aussi protéger l’accès en lecture au niveau de l’hébergement ou ajouter une authentification complète.

## 4. Comment fonctionne le calcul d’affectation

Le solveur utilisé est **Google OR-Tools CP-SAT**. Il cherche une affectation complète sous contraintes, puis améliore cette affectation selon les priorités décrites ci-dessous.

### 4.1 Préparation des groupes et des périodes

1. Pour chaque fiche d’examen, le système trouve les classes correspondant au niveau indiqué.
2. Chaque classe est décomposée en deux tâches : G1 et G2. Chacune doit recevoir exactement un professeur surveillant.
3. Les examens d’une même journée sont découpés en périodes dès qu’un examen commence ou se termine. Par exemple, si un examen se termine à 09 h alors qu’un autre continue jusqu’à 10 h, le calcul distingue la période avant 09 h et celle de 09 h à 10 h.
4. Les périodes permettent de recalculer précisément le nombre de groupes simultanés et le pool de remplaçants disponible.

### 4.2 Contraintes strictes

- Chaque groupe d’examen reçoit exactement un surveillant.
- Un professeur ne peut pas surveiller deux groupes dont les horaires se chevauchent, même si ces groupes relèvent de fiches d’examen différentes.
- Un même groupe de classe ne peut pas passer deux examens simultanés ; cette situation est refusée lors de la validation des données.
- Si le nombre de groupes simultanés dépasse le nombre de professeurs saisis, le calcul est refusé avec un message explicatif.

### 4.3 Équité des heures

Le calcul équilibre les heures de surveillance et les heures de remplacement entre les professeurs. Une période de remplacement est une période active d’examen pendant laquelle un professeur ne surveille aucun groupe ; les professeurs libres constituent alors le pool de remplaçants.

Le solveur effectue deux étapes :

1. Il minimise d’abord les écarts de charge, en prenant en compte les heures de surveillance et de remplacement et les écarts entre les charges les plus hautes et les plus basses.
2. Une fois le meilleur niveau d’équité trouvé dans le temps de calcul disponible, il cherche à réduire les conflits matière/classe sans dégrader cet équilibre.

Le solveur dispose d’une limite de temps pour chaque étape. Il peut donc retourner une solution faisable sans avoir prouvé qu’elle est mathématiquement optimale ; le statut du résultat indique si la solution est `OPTIMAL` ou `FEASIBLE`.

### 4.4 Conflits matière/classe

Le système signale un conflit lorsqu’un professeur surveille un examen dans une matière qu’il enseigne, ou une classe qu’il enseigne. Ces conflits constituent une **préférence à éviter**, pas une interdiction absolue : si les autres contraintes ou le temps disponible ne permettent pas de les éliminer, ils restent visibles dans le résultat et le rapport.

### 4.5 Salles et capacités

Les salles sont saisies et affectées dans l’interface, puis leur capacité maximale est jointe aux groupes et affichée dans les affectations et le rapport Word. Le solveur ne choisit pas les salles et ne vérifie pas que leur capacité est suffisante pour l’effectif d’un groupe : l’application ne dispose pas encore du nombre d’élèves par groupe. La capacité est actuellement une information de référence et d’affichage.

## 5. Structure technique

- `index.html` : interface, gestion des listes et calendrier, import/export, affichage des résultats et sauvegarde automatique via l’API.
- `app.py` : serveur HTTP, validation, solveur CP-SAT, stockage central protégé en écriture et génération du rapport Word.
- `data/current_state.json` : état de travail centralisé, créé lors de la première sauvegarde autorisée.
- `sauvegarde-examens-college-exemple.json` : jeu d’exemple importable ; ce fichier n’est pas automatiquement chargé à la place du travail de l’établissement.
- `data/` : fichiers de référence et données d’exemple.

## 6. Limites et améliorations possibles

- Une seule direction est prévue pour modifier les données ; l’application n’est pas conçue pour fusionner des modifications concurrentes.
- Les autres pages chargent l’état central à l’ouverture ou à l’actualisation ; les changements ne sont pas diffusés en direct aux pages déjà ouvertes.
- L’équilibrage est basé sur les minutes calculées et les périodes actives définies par les horaires saisis.
- Les capacités des salles sont affichées, mais l’effectif des élèves par groupe n’est pas encore géré ni comparé aux capacités.
- Le mot de passe actuel protège l’écriture, mais une protection de lecture et une gestion de comptes seraient nécessaires pour distinguer plusieurs utilisateurs ou masquer les données.
