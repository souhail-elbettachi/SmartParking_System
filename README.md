# Smart Parking System

[![tests](https://github.com/souhail-elbettachi/SmartParking_System/actions/workflows/tests.yml/badge.svg)](https://github.com/souhail-elbettachi/SmartParking_System/actions/workflows/tests.yml)

Application Django de gestion d'un parking : plan des places par zone, entrées et sorties
de véhicules, calcul du prix et ticket PDF.

![Tableau de bord et plan des places (données fictives)](docs/images/tableau-de-bord.png)

<details>
<summary>Page de paiement</summary>

![Page de paiement](docs/images/paiement.png)

</details>

## Fonctionnalités

- Tableau de bord : places libres et occupées, plan des quatre zones, recherche par plaque
- Graphiques d'occupation, au total et par zone
- Entrée d'un véhicule sur une place libre ; un véhicule déjà garé est refusé
- Prix : (tarif de la zone + supplément du type de véhicule) × heures commencées
- Page de paiement avant la sortie, puis reçu PDF avec QR code
- Historique avec recherche et impression, administration Django
- Accès réservé aux utilisateurs connectés

## Installation (Python 3.12 ou plus)

    git clone https://github.com/souhail-elbettachi/SmartParking_System.git
    cd SmartParking_System
    python -m venv .venv
    source .venv/bin/activate        # Windows : .venv\Scripts\activate
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py init_parking    # 4 zones de 10 places ; ajouter --demo pour des véhicules fictifs
    python manage.py createsuperuser
    python manage.py runserver

Puis ouvrir http://127.0.0.1:8000 et se connecter avec le compte créé.

## Configuration

| Variable | Rôle | Défaut |
|---|---|---|
| `DJANGO_DEBUG` | `0` en production | `1` |
| `DJANGO_SECRET_KEY` | obligatoire si `DJANGO_DEBUG=0` | clé de développement |
| `DJANGO_ALLOWED_HOSTS` | domaines autorisés, séparés par des virgules | vide |

## Organisation

| Fichier | Rôle |
|---|---|
| `management/models.py` | zones, places, types de véhicules, sessions, calcul du prix |
| `management/services.py` | règles d'entrée et de sortie |
| `management/tickets.py` | reçu PDF et QR code |
| `management/views.py` | pages web |
| `management/tests.py` | tests |

## Tests

    python manage.py test

## Limites

- L'occupation est saisie par un agent : aucun capteur ni lecture automatique de plaque.
- La durée maximale d'une zone est enregistrée mais ne déclenche pas encore d'alerte.

## Auteur

Souhail El Bettachi, Master Big Data & Intelligence Artificielle, Université Ibn Tofail
