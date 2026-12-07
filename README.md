# BIO-PRESENCE

Application Streamlit de pointage étudiant avec Supabase, cartes QR et lecteur d'empreintes R307.

La page Accueil présente les principaux modes de pointage, donne accès au pointage et à l'espace responsable, et fait défiler trois photos du projet toutes les 5 secondes. Le carrousel peut aussi être piloté ou mis en pause.

## Prérequis

- Python 3.11 ou plus récent
- Un projet Supabase
- Pour le lecteur biométrique : un capteur R307 et un adaptateur USB-série compatible

Streamlit installé dans l'environnement du projet : **1.68.0**. La dépendance demande Streamlit 1.68 ou plus récent, avant la version 2.

## Installation sous Windows

Depuis le dossier du projet, dans PowerShell :

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Sans activer l'environnement virtuel :

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Préparer Supabase

Dans le **SQL Editor** de Supabase, exécutez les scripts dans cet ordre :

1. `schema.sql` crée les tables des étudiants, des séances et des présences.
2. `schema_pointage.sql` ajoute les tables et colonnes utilisées pour les passages réels. Exécutez ce script une seule fois après `schema.sql`.
3. `schema_seance_classes.sql` active les séances communes à plusieurs classes et associe les séances existantes à leur classe actuelle. Exécutez ce script une seule fois après les deux précédents.
4. Remplissez `donnees_etudiants.sql` avec les vrais étudiants, puis exécutez-le.

Le modèle d'étudiants est vide tant que l'équipe n'y a pas ajouté ses données. Si l'application indique que les tables du pointage réel sont absentes, exécutez `schema_pointage.sql` dans Supabase. Pour utiliser les séances multi-classes, exécutez aussi `schema_seance_classes.sql`.

Créez `.streamlit/secrets.toml` avec les valeurs de votre projet :

```toml
SUPABASE_URL = "https://votre-projet.supabase.co"
SUPABASE_SECRET_KEY = "votre-cle-secrete"
MOT_DE_PASSE_RESPONSABLE = "choisissez-un-mot-de-passe"
```

Ne partagez pas ce fichier et ne publiez jamais la clé secrète. `.streamlit/secrets.toml` est exclu du dépôt par `.gitignore`.

## Lancer l'application

```powershell
.\.venv\Scripts\streamlit.exe run app.py
```

Le pointage est public. Le mot de passe responsable donne accès au tableau de bord, aux fiches étudiants, aux liens d'empreintes, aux séances et à l'historique.

## Déployer sur Streamlit Community Cloud

1. Envoyez les derniers changements sur GitHub.
2. Connectez-vous à [Streamlit Community Cloud](https://share.streamlit.io/) avec GitHub et créez une application.
3. Sélectionnez le dépôt `abdoul457/bio-presence`, la branche `main` et le fichier principal `app.py`.
4. Dans les paramètres avancés, choisissez Python 3.11 ou plus récent.
5. Dans **Secrets**, collez les mêmes clés que dans votre fichier local `.streamlit/secrets.toml`, avec les vraies valeurs de votre projet Supabase et un mot de passe responsable fort :

   ```toml
   SUPABASE_URL = "https://votre-projet.supabase.co"
   SUPABASE_SECRET_KEY = "votre-cle-secrete"
   MOT_DE_PASSE_RESPONSABLE = "votre-mot-de-passe"
   ```

6. Lancez le déploiement. L'application utilise `st.secrets` sur Streamlit Cloud et le fichier local `.streamlit/secrets.toml` pendant le développement. Ne publiez jamais ces valeurs sur GitHub.

L'application web hébergée ne peut pas accéder au lecteur R307 branché à votre ordinateur. Laissez le lecteur connecté à l'ordinateur local qui exécute la commande `lecteur.lecteur_empreinte`; il communique avec Supabase. L'accès à la caméra QR fonctionne sur l'adresse HTTPS fournie par Streamlit Cloud.

## Fonctionnement du pointage

- L'étudiant peut s'identifier avec son empreinte, une carte QR ou la saisie de secours du matricule.
- Le lecteur R307 conserve les modèles d'empreinte. Supabase ne reçoit que leur numéro, jamais une image d'empreinte.
- Le QR de la carte contient le matricule. L'image prise par la caméra n'est pas enregistrée dans la base ni dans un fichier.
- L'application cherche automatiquement une séance de la classe, le jour même, ouverte entre 30 minutes avant et 60 minutes après son début.
- Le statut est **Présent** de 30 minutes avant à 15 minutes après le début, puis **Retard** jusqu'à 60 minutes après.
- Une identification inconnue, une séance fermée ou un doublon ne crée pas une nouvelle présence. Les passages sont consignés dans le journal de pointage.
- La page Pointage affiche le dernier événement et actualise cette zone toutes les deux secondes. Après 30 secondes sans passage récent, elle indique « En attente d'un passage ».

Pour lire une carte QR, ouvrez l'application avec une adresse **HTTPS** ou **localhost** et autorisez l'accès à la caméra. La page Étudiants permet d'afficher et de télécharger chaque carte au format PNG.

## Créer une séance

1. Connectez-vous comme responsable.
2. Ouvrez la page **Séances**.
3. Saisissez l'intitulé, choisissez une ou plusieurs classes, une date et l'heure de début, puis créez la séance. Le pointage s'applique à tous les étudiants des classes sélectionnées.
4. Pour tester un passage, utilisez une séance du jour et vérifiez que l'heure actuelle se trouve dans sa plage d'ouverture.

Une classe ne peut pas avoir deux séances à la même date et à la même heure.

## Brancher le lecteur R307

Le lecteur utilise la bibliothèque Python **PyFingerprint 1.5** et la liaison série fournie par **pyserial**. PyFingerprint expose les commandes de lecture, de recherche, d'enrôlement et de suppression utilisées par le programme. La communication avec le capteur de l'équipe reste à vérifier sur le matériel réel.

Branchements via un adaptateur USB-série :

- `VCC` du R307 vers une alimentation adaptée à la notice du module ;
- `GND` du R307 vers `GND` de l'adaptateur ;
- `TX` du R307 vers `RX` de l'adaptateur ;
- `RX` du R307 vers `TX` de l'adaptateur.

Vérifiez la tension d'alimentation et les niveaux logiques acceptés par le capteur et l'adaptateur avant de les relier. Ne raccordez pas leurs broches si leurs niveaux électriques ne sont pas compatibles.

Dans le **Gestionnaire de périphériques Windows**, repérez le numéro attribué à l'adaptateur dans **Ports (COM et LPT)**. PyFingerprint utilise une vitesse série de 57600 bauds. Remplacez `COM5` dans les commandes ci-dessous par le port observé :

```powershell
.\.venv\Scripts\python.exe -m lecteur.lecteur_empreinte --port COM5
```

Pour enrôler un étudiant, avec son accord :

```powershell
.\.venv\Scripts\python.exe -m lecteur.lecteur_empreinte --port COM5 --enroler MATRICULE
```

Pour supprimer un modèle du capteur et son lien dans Supabase :

```powershell
.\.venv\Scripts\python.exe -m lecteur.lecteur_empreinte --port COM5 --supprimer ID_MODELE
```

La page Empreintes retire seulement le lien en base ; la commande du lecteur supprime aussi le modèle du capteur. Si le capteur ou le port COM est introuvable, vérifiez l'alimentation, le câblage, le pilote USB-série et le numéro COM.

## Couleurs de l'interface

Le thème clair reprend les teintes du logo :

- Bleu principal : `#1B5F9E`
- Bleu marine : `#0B2644`
- Accent or : `#FEB702`
- Fond : `#F2F6FB`
- Cartes : `#FFFFFF`
- Texte : `#102B46`

Pour changer les couleurs, modifiez les valeurs correspondantes dans `.streamlit/config.toml`, puis redémarrez Streamlit. Les finitions communes et les couleurs des statuts sont dans `style.py`. Gardez le texte foncé sur fond clair ; les associations de texte et de fond des statuts sont choisies pour conserver un contraste d'au moins 4,5:1.

## Tests et commandes utiles

Afficher la version installée :

```powershell
.\.venv\Scripts\streamlit.exe --version
```

Exécuter les tests :

```powershell
.\.venv\Scripts\python.exe -m unittest discover -v
```

Compiler tous les fichiers Python du projet :

```powershell
Get-ChildItem -Recurse -Filter '*.py' |
  Where-Object { $_.FullName -notmatch '\\.venv\\|\\__pycache__\\' } |
  ForEach-Object { .\.venv\Scripts\python.exe -m py_compile $_.FullName }
```
