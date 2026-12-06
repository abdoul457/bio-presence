import tomllib
from functools import lru_cache
from pathlib import Path

from supabase import Client, create_client


@lru_cache(maxsize=1)
def obtenir_client() -> Client:
    """Crée et met en cache le client Supabase depuis le fichier de secrets."""
    chemin_secrets = Path(__file__).parent / ".streamlit" / "secrets.toml"
    try:
        with chemin_secrets.open("rb") as fichier:
            secrets = tomllib.load(fichier)
    except FileNotFoundError as exc:
        raise RuntimeError(
            "Configurez SUPABASE_URL et SUPABASE_SECRET_KEY dans "
            ".streamlit/secrets.toml."
        ) from exc
    except tomllib.TOMLDecodeError as exc:
        raise RuntimeError(
            "Le fichier .streamlit/secrets.toml contient une erreur de format."
        ) from exc

    try:
        url = secrets["SUPABASE_URL"]
        cle = secrets["SUPABASE_SECRET_KEY"]
    except KeyError as exc:
        raise RuntimeError(
            "Configurez SUPABASE_URL et SUPABASE_SECRET_KEY dans "
            ".streamlit/secrets.toml."
        ) from exc

    if (
        not isinstance(url, str)
        or not isinstance(cle, str)
        or not url.strip()
        or not cle.strip()
    ):
        raise RuntimeError(
            "Configurez SUPABASE_URL et SUPABASE_SECRET_KEY dans "
            ".streamlit/secrets.toml."
        )

    try:
        return create_client(url.strip(), cle.strip())
    except ValueError as exc:
        raise RuntimeError(
            "SUPABASE_URL ou SUPABASE_SECRET_KEY est invalide."
        ) from exc


def tester_connexion() -> int:
    """Vérifie l'accès à la table etudiant et renvoie son nombre de lignes."""
    resultat = (
        obtenir_client()
        .table("etudiant")
        .select("matricule", count="exact")
        .limit(0)
        .execute()
    )
    if resultat.count is None:
        raise RuntimeError("Supabase n'a pas renvoyé le nombre d'étudiants.")
    return resultat.count
