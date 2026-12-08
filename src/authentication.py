import sqlite3

from datetime import datetime, timezone

from argon2 import PasswordHasher
from argon2.exceptions import (
    VerifyMismatchError,
    VerificationError,
    InvalidHashError
)

from email_validator import (
    validate_email,
    EmailNotValidError
)

from src.database import (
    obtenir_connexion,
    initialiser_base
)


# Configuration du hachage des mots de passe
PH = PasswordHasher(
    time_cost=3,
    memory_cost=65536,
    parallelism=4
)


def date_actuelle():
    """Retourne la date actuelle en UTC."""

    return datetime.now(timezone.utc).isoformat()


def normaliser_email(email):
    """Valide et normalise une adresse email."""

    try:
        resultat = validate_email(
            email.strip(),
            check_deliverability=False
        )

        return resultat.normalized.casefold()

    except EmailNotValidError:
        raise ValueError(
            "Adresse électronique invalide."
        )


def valider_mot_de_passe(mot_de_passe):
    """Vérifie les exigences du mot de passe."""

    if len(mot_de_passe) < 15:
        raise ValueError(
            "Le mot de passe doit contenir "
            "au moins 15 caractères."
        )

    if len(mot_de_passe) > 128:
        raise ValueError(
            "Le mot de passe est trop long."
        )


def hacher_mot_de_passe(mot_de_passe):
    """Protège le mot de passe avec Argon2id."""

    valider_mot_de_passe(mot_de_passe)

    return PH.hash(mot_de_passe)


def verifier_mot_de_passe(
    mot_de_passe,
    empreinte
):
    """Vérifie un mot de passe."""

    try:
        return PH.verify(
            empreinte,
            mot_de_passe
        )

    except (
        VerifyMismatchError,
        VerificationError,
        InvalidHashError
    ):
        return False


def creer_utilisateur(
    prenom,
    nom,
    email,
    mot_de_passe,
    conditions_acceptees,
    confidentialite_lue,
    version_conditions,
    version_confidentialite
):
    """Crée un nouveau compte utilisateur."""

    prenom = prenom.strip()
    nom = nom.strip()

    if not prenom or not nom:
        raise ValueError(
            "Le nom et le prénom sont obligatoires."
        )

    if len(prenom) > 100 or len(nom) > 100:
        raise ValueError(
            "Nom ou prénom trop long."
        )

    if not conditions_acceptees:
        raise ValueError(
            "Vous devez accepter les "
            "conditions d'utilisation."
        )

    if not confidentialite_lue:
        raise ValueError(
            "Vous devez prendre connaissance "
            "de la politique de confidentialité."
        )

    if not version_conditions or not version_confidentialite:
        raise ValueError(
            "Versions des documents manquantes."
        )

    email = normaliser_email(email)

    empreinte = hacher_mot_de_passe(
        mot_de_passe
    )

    date = date_actuelle()

    initialiser_base()

    connexion = obtenir_connexion()

    try:
        curseur = connexion.execute(
            """
            INSERT INTO users (
                first_name,
                last_name,
                email,
                password_hash,
                created_at,
                terms_version,
                terms_accepted_at,
                privacy_version,
                privacy_acknowledged_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                prenom,
                nom,
                email,
                empreinte,
                date,
                version_conditions,
                date,
                version_confidentialite,
                date
            )
        )

        connexion.commit()

        return curseur.lastrowid

    except sqlite3.IntegrityError:
        connexion.rollback()

        raise ValueError(
            "Impossible de créer ce compte. "
            "Cette adresse électronique est "
            "peut-être déjà utilisée."
        )

    finally:
        connexion.close()


def authentifier_utilisateur(
    email,
    mot_de_passe
):
    """Authentifie un utilisateur existant."""

    if len(mot_de_passe) > 128:
        return None

    try:
        email = normaliser_email(email)

    except ValueError:
        return None

    connexion = obtenir_connexion()

    try:
        utilisateur = connexion.execute(
            """
            SELECT *
            FROM users
            WHERE email = ?
            """,
            (email,)
        ).fetchone()

        if utilisateur is None:
            return None

        if not verifier_mot_de_passe(
            mot_de_passe,
            utilisateur["password_hash"]
        ):
            return None

        # Actualisation du hachage si nécessaire
        if PH.check_needs_rehash(
            utilisateur["password_hash"]
        ):
            nouvelle_empreinte = PH.hash(
                mot_de_passe
            )

            connexion.execute(
                """
                UPDATE users
                SET password_hash = ?
                WHERE id = ?
                """,
                (
                    nouvelle_empreinte,
                    utilisateur["id"]
                )
            )

            connexion.commit()

        # Informations accessibles à la session
        return {
            "id": utilisateur["id"],
            "first_name": utilisateur["first_name"],
            "last_name": utilisateur["last_name"],
            "email": utilisateur["email"],
            "created_at": utilisateur["created_at"],
            "terms_version": utilisateur["terms_version"],
            "privacy_version": utilisateur["privacy_version"]
        }

    finally:
        connexion.close()