import sqlite3
from pathlib import Path

# Chemin principal du projet
RACINE = Path(__file__).resolve().parent.parent

# Emplacement de la base de données
DOSSIER_STORAGE = RACINE / "storage"
DB_PATH = DOSSIER_STORAGE / "veriloss.db"


def obtenir_connexion():
    """Ouvre une connexion à la base de données."""

    DOSSIER_STORAGE.mkdir(
        parents=True,
        exist_ok=True
    )

    connexion = sqlite3.connect(
        DB_PATH,
        timeout=10
    )

    connexion.row_factory = sqlite3.Row

    connexion.execute("PRAGMA foreign_keys = ON")

    return connexion


def initialiser_base():
    """Crée les tables nécessaires à VeriLoss."""

    connexion = obtenir_connexion()

    try:
        connexion.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL,
                terms_version TEXT NOT NULL,
                terms_accepted_at TEXT NOT NULL,
                privacy_version TEXT NOT NULL,
                privacy_acknowledged_at TEXT NOT NULL
            )
        """)

        connexion.commit()

    finally:
        connexion.close()


if __name__ == "__main__":
    initialiser_base()

    print("Base de données initialisée avec succès.")
    print(f"Emplacement : {DB_PATH}")