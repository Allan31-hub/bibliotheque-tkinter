# Gestion de bibliothèque (Python / Tkinter)

Application codé en Python avec interface graphique Tkinter :
- Connexion / Création de compte
- Catalogue (recherche + filtre)
- Emprunt / retour
- Réservations FIFO (file d’attente)
- Pénalités (retard, perte, endommagement) avec paiement
- Historique emprunts & pénalités
- Administration -> (ajout/suppression livres et exemplaires)


## Lancement
- `python main.py`

# Identifiants
- Un compte admin est disponible :
  - utilisateur: admin
  - mot de passe: admin

# Données
données stockées en local (JSON) par le module `storage`.
Les exports CSV sont créés dans le dossier :`exports/`

# Fonctionnement FIFO (réservations)
- Si un livre n’a plus d’exemplaire disponible, l’utilisateur peut réserver.
- À chaque retour d’un exemplaire l’exemplaire est attribué au premier de la file :
la réservation passe en `prete`
l’exemplaire passe en `reserve`
- Ensuite l’utilisateur peut emprunter sa réservation depuis “Mes emprunts”.

## Structure (résumé)
- `src/app.py` : application Tkinter + navigation
- `src/views/` : vues UI
- `src/services/` : métier (auth, emprunts, pénalités, réservations, admin, export)
- `src/storage.py` : lecture/écriture DB
- `exports/` : exports CSV
