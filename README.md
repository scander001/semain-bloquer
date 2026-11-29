# Surveillance collège — planificateur d’examens

Interface organisée autour d’un tableau de bord, d’une navigation latérale et d’un parcours clair : professeurs → classes → calendrier → salles → affectations. Adaptée aux petits écrans. Les données de travail sont centralisées dans un fichier JSON sur le serveur et rechargées automatiquement ; le serveur exécute Google OR-Tools CP-SAT et génère les rapports Word.

## Fonctionnalités

- Référentiel modifiable des matières.
- Professeurs : nom, matière(s) enseignée(s), classes enseignées.
- Classes des niveaux 7ème, 8ème et 9ème, avec groupes G1 et G2.
- Fiches de calendrier séparées par niveau, même si les examens ont lieu le même jour.
- Les chevauchements partiels sont gérés : le même professeur n’est jamais affecté à deux groupes simultanément ; après la fin d’un examen plus court, ses surveillants redeviennent disponibles pour les périodes suivantes.
- À chaque période, les professeurs qui ne surveillent aucun groupe actif constituent le pool de remplaçants. Les heures de réserve sont comptées par période.
- Référentiel central des salles avec capacité maximale d’élèves, modifiable et supprimable ; les affectations choisissent ensuite une salle de cette liste.
- Vérification côté interface : une salle ne peut pas être choisie pour deux groupes dont les examens se chevauchent.
- CP-SAT équilibre d’abord les heures de surveillance/remplacement, puis minimise les conflits matière/classe ; les conflits restants sont signalés.
- Statistiques par professeur : heures de surveillance, de remplacement et de travail, nombres de groupes/périodes et conflits.
- Rapport Word `.docx` avec les listes de surveillance et pools de remplaçants par période, puis les statistiques individuelles.
- Import/export JSON détaillé.

## Jeu de test

Le fichier `sauvegarde-examens-college-exemple.json` constitue un exemple importable et utilise les dates confirmées : lundi 30 novembre, mardi 1er décembre et mercredi 2 décembre 2026. Le jeu comprend 18 professeurs fictifs nommés Prof1 à Prof18, 16 classes, 12 fiches d’examen et un référentiel de 16 salles de test (utilisées dans les salles de groupes). Il comprend volontairement le chevauchement du mardi (8ème, 08:00–09:00 ; 9ème, 08:00–10:00).

Le dossier `data/` contient `subjects.json`, `levels.json`, `classes.json`, `teachers.json`, `rooms.json` et `exams.json`. Le jeu est fictif et ne remplace pas vos données réelles.

## Démarrer pour un test local

- **Windows :** double-cliquer sur `lancer_windows.bat`.
- **macOS/Linux :** lancer `bash lancer_macos_linux.sh` dans le dossier du projet.
- Lire `LISEZ_MOI_TEST_LOCAL.md` pour les étapes détaillées. Les scripts installent les dépendances, demandent un mot de passe local et démarrent le serveur sur `http://127.0.0.1:4173`.

Dans le navigateur, ouvrir `http://127.0.0.1:4173`, se connecter comme directeur, puis importer `sauvegarde-examens-college-exemple.json`. Ne pas ouvrir `index.html` directement : le navigateur doit passer par le serveur pour appeler le solveur et générer les fichiers Word.

## Déploiement serveur

À la première utilisation, configurez un mot de passe administrateur dans la variable d’environnement `EXAM_ADMIN_PASSWORD` (ne le mettez pas dans le code ni dans un fichier public). Le directeur se connecte depuis l’application ; toute modification est automatiquement écrite dans `data/current_state.json`, puis rechargée par les autres navigateurs. Le chemin peut être remplacé par `EXAM_STATE_FILE`. Seuls les utilisateurs possédant le mot de passe peuvent modifier ou importer ; l’export JSON reste disponible pour créer une copie de secours. En production, utilisez HTTPS et un stockage serveur persistant.
