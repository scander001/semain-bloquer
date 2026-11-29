# Tester le planificateur sur votre ordinateur

Ce paquet contient le code et un jeu d’essai fictif. Il ne contient pas de vraies données de l’établissement, de mot de passe, de jeton GitHub, ni d’environnement Python déjà installé.

## Windows

1. Décompressez tout le ZIP dans un dossier normal, par exemple `Documents/planificateur-examens-college`.
2. Vérifiez que Python 3 est installé. Si nécessaire, installez-le depuis [python.org](https://www.python.org/downloads/windows/) et cochez l’option permettant d’utiliser Python depuis le terminal.
3. Dans le dossier décompressé, double-cliquez sur `lancer_windows.bat`.
4. Au premier lancement, le script crée un environnement Python, installe les bibliothèques nécessaires, puis demande deux fois de choisir un mot de passe local de 12 caractères minimum. La saisie du mot de passe ne s’affiche pas dans le terminal. Choisissez un mot de passe de test qui n’est utilisé nulle part ailleurs. Il n’est pas stocké dans le code.
5. Laissez la fenêtre noire ouverte. Dans votre navigateur, ouvrez **http://127.0.0.1:4173**.
6. Dans l’application, cliquez sur **Connexion directeur** et saisissez le même mot de passe local.
7. Pour charger le jeu d’essai, cliquez sur **Importer JSON**, sélectionnez `sauvegarde-examens-college-exemple.json` dans le dossier décompressé et confirmez le remplacement.

## macOS ou Linux

1. Décompressez le ZIP.
2. Ouvrez Terminal et placez-vous dans le dossier décompressé (`cd chemin/vers/planificateur-examens-college`).
3. Lancez `bash lancer_macos_linux.sh`.
4. Au premier lancement, choisissez et confirmez le mot de passe local (12 caractères minimum). Gardez le terminal ouvert.
5. Dans le navigateur, ouvrez **http://127.0.0.1:4173**, connectez-vous comme directeur, puis importez `sauvegarde-examens-college-exemple.json`.

## Données et arrêt

- Le jeu d’essai est fictif. Le fichier importable contient 18 professeurs, 16 classes, 16 salles de 30 places et les 12 examens de test.
- Après l’import, les changements sont enregistrés automatiquement dans `data/current_state.json` sur cet ordinateur. Ce fichier est local à cette copie du projet ; il ne se synchronise pas automatiquement avec d’autres ordinateurs.
- Le mot de passe doit être saisi à chaque redémarrage du serveur. Utilisez le même si vous devez modifier ensuite les données enregistrées.
- Pour arrêter l’application, revenez au terminal et appuyez sur **Ctrl+C**.
- Ne partagez pas `data/current_state.json` si vous y avez saisi des données réelles. Il est exclu du dépôt Git par `.gitignore`.

## Dépannage rapide

- Si le port 4173 est déjà utilisé, fermez l’autre instance de l’application ou modifiez `PORT` dans `lancer_local.py`.
- Si la connexion échoue, vérifiez que le serveur fonctionne encore dans le terminal et que le mot de passe saisi est celui choisi au démarrage.
- Si l’import échoue, sélectionnez le fichier `sauvegarde-examens-college-exemple.json` complet, sans l’ouvrir puis le réenregistrer dans un tableur.
