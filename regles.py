import csv
import io
from datetime import datetime


OUVERTURE_AVANT = 30
LIMITE_PRESENT = 15
LIMITE_RETARD = 60


def calculer_statut(debut: datetime, maintenant: datetime) -> str | None:
    """Renvoie le statut du pointage, ou None hors de la plage autorisée."""
    ecart_minutes = (maintenant - debut).total_seconds() / 60
    if ecart_minutes < -OUVERTURE_AVANT or ecart_minutes > LIMITE_RETARD:
        return None
    if ecart_minutes <= LIMITE_PRESENT:
        return "Présent"
    return "Retard"


def statut_sans_pointage(fin_delai: datetime, maintenant: datetime) -> str:
    """Classe un étudiant non pointé en Non pointé ou Absent."""
    return "Non pointé" if maintenant <= fin_delai else "Absent"


def calculer_taux_presence(presents: int, retards: int, inscrits: int) -> float:
    """Calcule le taux de présents et retardataires parmi les inscrits."""
    if inscrits <= 0:
        return 0.0
    return (presents + retards) / inscrits * 100


def generer_csv(lignes: list[dict[str, str]], colonnes: list[str]) -> bytes:
    """Produit un CSV séparé par des points-virgules pour Excel en français."""
    contenu = io.StringIO(newline="")
    redacteur = csv.DictWriter(
        contenu,
        fieldnames=colonnes,
        delimiter=";",
        lineterminator="\n",
        extrasaction="ignore",
    )
    redacteur.writeheader()
    redacteur.writerows(lignes)
    return contenu.getvalue().encode("utf-8-sig")
