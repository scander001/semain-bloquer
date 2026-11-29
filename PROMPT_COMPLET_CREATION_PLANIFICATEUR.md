# Prompt professionnel — Création du planificateur d’examens

> **Utilisation :** joindre à ChatGPT le fichier `DONNEES_ET_CAHIER_DES_CHARGES_A_JOINDRE.md`, puis copier-coller tout le prompt ci-dessous. Le fichier des données est la source de vérité pour le jeu d’essai et les horaires.

---

## PROMPT À COPIER DANS CHATGPT

Agis comme un **ingénieur logiciel senior**, spécialisé en applications web de gestion scolaire, optimisation combinatoire, sécurité applicative et expérience utilisateur en français.

### Mission

Créer une application web complète, professionnelle et exécutable de **planification des examens et d’affectation des surveillants** pour un collège. L’application doit gérer les professeurs, leurs matières et classes, les classes par niveau, les examens, les salles et leurs capacités, calculer une proposition d’affectation, présenter les remplaçants par période, puis produire un rapport Word.

J’ajoute un document intitulé **« Données et cahier des charges à joindre au prompt »**. Lis-le intégralement avant de coder. Il contient les données fictives de test, le calendrier confirmé, les contraintes métier et les règles à ne pas modifier. **Ne change pas les horaires ou dates explicitement fournis, même si certains examens se chevauchent : ces chevauchements sont voulus.**

### Méthode de travail attendue

1. Commence par résumer en quelques lignes l’architecture proposée et les fichiers qui seront créés.
2. Construis ensuite le projet complet dans l’espace de travail disponible. Ne te limite pas à un exemple, une maquette, du pseudo-code ou des extraits isolés.
3. Si une décision technique mineure manque, choisis une option sûre et documente-la. Ne pose une question que si une information réellement indispensable manque.
4. Exécute les tests de syntaxe, les tests métier principaux et un test de démarrage. Corrige les erreurs avant de conclure.
5. Termine par les instructions exactes d’installation, de configuration du mot de passe, de démarrage, d’accès au site, d’import/export et de sauvegarde du serveur.

### Architecture technique

Utilise une architecture simple à installer et à maintenir :

- **Interface :** HTML, CSS et JavaScript accessibles, responsive, en français.
- **Serveur :** Python, avec des routes API clairement séparées pour l’état central, l’authentification, le calcul des affectations et l’export Word.
- **Optimisation :** Google OR-Tools CP-SAT.
- **Rapport :** format Word moderne `.docx`, par exemple avec `python-docx`.
- **Stockage central :** fichier JSON sur le serveur, par défaut `data/current_state.json`, dont le chemin peut être configuré. Le serveur doit utiliser un stockage persistant en production.

Fournis au minimum : le code de l’application, les dépendances, un fichier `.gitignore` prudent, un README en français, un document de description technique, les données d’exemple importables, ainsi que les tests utiles.

### Règles d’enregistrement des données

- Le fichier central du serveur est la **source de vérité**. Au chargement de l’application, les données sont lues depuis le serveur et s’affichent automatiquement dans le navigateur.
- Toute modification validée doit mettre à jour le JSON central automatiquement : matières, professeurs, classes, examens, salles, affectations et import de sauvegarde.
- Ne crée **aucun bouton « Sauvegarder »**. L’interface doit afficher un indicateur discret de chargement/enregistrement/synchronisation/erreur.
- Dans les actions principales de sauvegarde, conserver uniquement **Importer JSON** et **Exporter JSON**, avec le contrôle d’accès nécessaire. Le jeu d’exemple peut être fourni comme fichier JSON importable ; ne le présente pas comme le travail réel de l’établissement et ne remplace jamais les données sans confirmation.
- L’écriture du fichier doit être atomique (écriture temporaire puis remplacement), valider le JSON et éviter de laisser un fichier partiellement écrit.
- Si le serveur est indisponible ou l’enregistrement échoue, afficher clairement que les données ne sont pas synchronisées. Ne prétends jamais qu’une modification est sauvegardée si l’API a échoué.
- Au démarrage, si aucune sauvegarde centrale n’existe, afficher un état initial explicite et permettre d’importer les données. Ne remplace pas silencieusement un état central existant par le stockage local d’un navigateur.
- Comme un seul directeur modifie les données, aucune fusion multi-utilisateur n’est requise. Toutefois, protéger contre une écriture ancienne si plusieurs onglets restent ouverts : utiliser si possible un numéro de version ou un `updatedAt` et prévenir en cas de conflit.

### Accès et sécurité

- Un seul directeur est autorisé à modifier les données. L’application peut être consultable en lecture seule par les autres visiteurs, selon la politique retenue.
- Protéger **côté serveur** toutes les routes qui modifient les données ou importent un JSON. Une simple désactivation de boutons dans le navigateur ne constitue pas une protection.
- Configurer le mot de passe directeur par une variable d’environnement nommée `EXAM_ADMIN_PASSWORD`. Ne jamais inclure de mot de passe réel dans le code, le JSON, le dépôt, le README ou les journaux.
- En l’absence de configuration du mot de passe, refuser les écritures et afficher clairement que l’application est en lecture seule.
- Ne stocke pas le mot de passe en clair dans `localStorage` ou `sessionStorage`. Utilise un mécanisme de session côté serveur, sécurisé par cookie `HttpOnly`, `SameSite` et `Secure` en production, ou explique précisément les limites si l’environnement local ne permet pas cette méthode.
- Protéger contre l’accès direct au fichier JSON par une route statique publique. Utiliser HTTPS pour tout déploiement accessible sur Internet ; recommander une sauvegarde régulière du fichier de données.
- Expliquer ce que le mot de passe protège ou ne protège pas. Si les données ne doivent pas être consultables par les visiteurs non connectés, protéger aussi les routes de lecture et d’export.

### Gestion des données métier

- Matières : ajouter, modifier ou supprimer une matière, avec vérification des doublons.
- Professeurs : nom, une ou plusieurs matières enseignées et liste des classes enseignées ; édition et suppression.
- Classes : nom et niveau distinct parmi 7ème, 8ème et 9ème ; édition et suppression.
- Groupes : chaque classe produit deux groupes d’examen distincts, G1 et G2.
- Examens : date, niveau, matière, début, fin et libellé facultatif. Garder une fiche séparée pour chaque niveau ; ne pas regrouper 7ème, 8ème et 9ème dans une même fiche.
- Salles : référentiel distinct, avec identifiant, nom et capacité maximale entière strictement positive en élèves. Ajouter, modifier, supprimer, importer, exporter et afficher cette capacité dans la liste, les choix de salle, les résultats et le rapport Word.
- Affectation des salles : choisir une salle du référentiel pour chaque groupe. Ne pas utiliser la même salle pour des groupes dont les examens se chevauchent. Préserver les anciennes affectations si une fiche est modifiée de façon compatible ; avertir avant une suppression qui retire des affectations.
- Import JSON : vérifier la structure et demander confirmation avant de remplacer les données centrales. Un import accepté devient lui-même une modification sauvegardée automatiquement.
- Export JSON : inclure toutes les données utiles, les salles et capacités, et éventuellement les résultats générés, avec version du format et date d’export.

**Capacité des salles :** afficher et conserver `maxStudents`. Si les effectifs d’élèves par groupe sont disponibles, comparer l’effectif à la capacité, signaler ou interdire les salles trop petites selon la règle retenue. Si aucun effectif n’est fourni, ne prétends pas que le solveur vérifie la capacité : indique clairement que la capacité est enregistrée et affichée, mais non contrôlée par rapport au nombre réel d’élèves.

### Algorithme d’affectation CP-SAT

Modélise chaque tâche de surveillance comme un groupe G1/G2 d’une classe pour une fiche d’examen. Pour chaque tâche, affecte exactement un professeur.

**Contraintes strictes :**

1. Un groupe doit avoir exactement un surveillant.
2. Un professeur ne peut pas surveiller deux groupes pendant des intervalles qui se chevauchent, y compris entre fiches de niveaux différentes.
3. Un même groupe de classe ne peut pas avoir deux examens simultanés. Valider et expliquer cette erreur avant le calcul.
4. Si le nombre de groupes simultanés dépasse le nombre de professeurs disponibles, retourner un message d’insuffisance compréhensible ; ne pas créer une affectation incomplète présentée comme valide.
5. Traiter correctement les limites des intervalles : une tâche qui se termine exactement quand l’autre commence n’est pas un chevauchement.

**Conflits souples :** un professeur qui enseigne la matière ou la classe concernée est une affectation à éviter, mais pas une contrainte impossible à satisfaire. La signaler clairement, la pénaliser après l’équité et ne jamais masquer les conflits restants.

**Remplaçants et équité :**

- Segmenter chaque journée à tous les débuts et fins d’examens.
- Pour chaque période active, calculer les professeurs affectés à la surveillance et le pool de professeurs libres, en excluant tout professeur qui surveille un groupe simultané.
- Recalculer le pool dès qu’un examen commence ou se termine ; les examens simultanés peuvent partager un pool de réserve pour la période correspondante.
- Répartir équitablement les heures de surveillance et de remplacement entre les professeurs. Prioriser l’équité des charges, puis réduire les conflits matière/classe sans dégrader l’équité déjà obtenue.
- Utiliser une limite de temps de calcul configurable. Distinguer clairement une solution optimale prouvée d’une solution faisable trouvée avant la limite.

Le résultat doit inclure les fiches d’examen, le surveillant de chaque classe/groupe, la salle, sa capacité, les conflits, les remplaçants par segment temporel, les statistiques par professeur et les avertissements. Calculer les heures selon les minutes réelles et éviter le double comptage lors des chevauchements.

### Interface attendue

Créer une interface nette, lisible et entièrement en français, adaptée ordinateur/tablette/mobile, avec une navigation distincte vers :

1. Tableau de bord
2. Matières
3. Professeurs
4. Classes
5. Calendrier des examens
6. Liste des salles
7. Affectation des salles aux groupes
8. Résultats et statistiques

Afficher clairement les erreurs de validation, les examens simultanés, les conflits résiduels, les salles manquantes, les capacités inconnues et l’état de synchronisation du serveur. Prévoir une confirmation avant les suppressions et les remplacements de données par import.

### Rapport Word

Le `.docx` doit contenir :

- date et matière de chaque examen, avec niveau et horaires ;
- ligne distincte pour chaque classe et groupe ;
- salle, capacité maximale de la salle et professeur surveillant ;
- conflits et avertissements ;
- pool de remplaçants par période ;
- statistiques individuelles de surveillance, remplacement et total de travail.

### Tests et critères d’acceptation

Utilise le jeu d’essai fourni dans le document joint. Écris des tests automatisés qui vérifient au minimum :

- les 12 fiches sont conservées séparément par niveau ;
- les chevauchements explicitement voulus sont acceptés ;
- un professeur ne surveille jamais deux tâches qui se chevauchent ;
- le pool de remplaçants change à la fin d’un examen plus court ;
- chaque groupe possède au plus une salle et la salle n’est pas réutilisée pendant un chevauchement ;
- les capacités des salles arrivent dans les résultats et le DOCX ;
- les écritures serveur non authentifiées sont refusées ;
- un import/export JSON conserve les données ;
- l’application démarre et les API renvoient des réponses compréhensibles.

N’affirme pas que le solveur garantit l’absence de tout conflit matière/classe si ces conflits sont souples. N’affirme pas que les capacités sont respectées par les effectifs sans données d’effectifs. À la fin, fournis un résumé des fichiers produits, les commandes d’installation et de démarrage, la configuration sécurisée du mot de passe, les tests exécutés et les limites restantes.
