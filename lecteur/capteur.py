import time
from typing import Callable, TypeVar

import serial
from pyfingerprint.pyfingerprint import PyFingerprint


_CAPTEURS: dict[str, PyFingerprint] = {}
_Resultat = TypeVar("_Resultat")


def _obtenir_capteur(port: str) -> PyFingerprint:
    if port in _CAPTEURS:
        return _CAPTEURS[port]

    try:
        capteur = PyFingerprint(port, 57600, 0xFFFFFFFF, 0x00000000)
        if not capteur.verifyPassword():
            raise RuntimeError(
                "Mot de passe du capteur R307 incorrect. Vérifiez sa configuration."
            )
    except (serial.SerialException, OSError) as exc:
        raise RuntimeError(
            f"Capteur R307 introuvable sur {port}. "
            "Vérifiez le branchement USB-série et le port COM."
        ) from exc
    except Exception as exc:
        if type(exc) is not Exception:
            raise
        raise RuntimeError(
            f"Impossible d'initialiser le capteur R307 sur {port} : {exc}"
        ) from exc

    _CAPTEURS[port] = capteur
    return capteur


def _communiquer(
    port: str,
    operation: Callable[..., _Resultat],
    *arguments: object,
) -> _Resultat:
    try:
        return operation(*arguments)
    except Exception as exc:
        if type(exc) is not Exception:
            raise
        raise RuntimeError(
            f"Erreur de communication avec le capteur R307 sur {port} : {exc}"
        ) from exc


def attendre_doigt(port: str) -> int | None:
    """Attend un doigt, renvoie son modèle reconnu ou None s'il est inconnu."""
    capteur = _obtenir_capteur(port)
    while not _communiquer(port, capteur.readImage):
        time.sleep(0.15)

    _communiquer(port, capteur.convertImage, 0x01)
    position, _ = _communiquer(port, capteur.searchTemplate)
    identifiant = None if position == -1 else position

    while _communiquer(port, capteur.readImage):
        time.sleep(0.15)
    return identifiant


def enroler(port: str) -> int:
    """Enregistre deux lectures du même doigt et renvoie son identifiant."""
    capteur = _obtenir_capteur(port)
    print("Posez le doigt à enregistrer sur le capteur.")
    while not _communiquer(port, capteur.readImage):
        time.sleep(0.15)
    _communiquer(port, capteur.convertImage, 0x01)

    print("Retirez le doigt.")
    while _communiquer(port, capteur.readImage):
        time.sleep(0.15)

    print("Replacez le même doigt sur le capteur.")
    while not _communiquer(port, capteur.readImage):
        time.sleep(0.15)
    _communiquer(port, capteur.convertImage, 0x02)

    if not _communiquer(port, capteur.createTemplate):
        raise RuntimeError(
            "Les deux lectures ne correspondent pas. Recommencez l'enrôlement."
        )
    return _communiquer(port, capteur.storeTemplate)


def supprimer(id_modele: int, port: str) -> None:
    """Supprime un modèle d'empreinte dans le capteur."""
    if id_modele < 0:
        raise ValueError("L'identifiant du modèle doit être positif.")
    capteur = _obtenir_capteur(port)
    try:
        supprime = _communiquer(port, capteur.deleteTemplate, id_modele)
    except ValueError as exc:
        raise ValueError("Identifiant de modèle invalide pour ce capteur.") from exc
    if not supprime:
        raise RuntimeError(f"Le capteur n'a pas supprimé le modèle {id_modele}.")
