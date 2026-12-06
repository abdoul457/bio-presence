import argparse
import sys

import httpx
from postgrest.exceptions import APIError

from db import obtenir_client
from lecteur import capteur
from pointage import enregistrer_pointage


def main() -> int:
    analyseur = argparse.ArgumentParser(
        description="Lecture et gestion des empreintes du capteur R307."
    )
    analyseur.add_argument(
        "--port",
        required=True,
        help="Port série du capteur, par exemple COM5.",
    )
    actions = analyseur.add_mutually_exclusive_group()
    actions.add_argument(
        "--enroler",
        metavar="MATRICULE",
        help="Enrôle un doigt et associe son modèle à un étudiant.",
    )
    actions.add_argument(
        "--supprimer",
        metavar="ID_MODELE",
        type=int,
        help="Supprime un modèle du capteur et son lien dans la base.",
    )
    arguments = analyseur.parse_args()

    try:
        client = obtenir_client()
        if arguments.enroler is not None:
            matricule = arguments.enroler.strip()
            if not matricule:
                print("Champ vide : saisissez un matricule.", file=sys.stderr)
                return 1
            etudiants = (
                client.table("etudiant")
                .select("matricule")
                .eq("matricule", matricule)
                .limit(1)
                .execute()
                .data
            )
            if not etudiants:
                print("Identification inconnue : ce matricule n'existe pas.")
                return 1

            id_modele = capteur.enroler(arguments.port)
            client.table("empreinte").insert(
                {"id_modele": id_modele, "matricule": matricule}
            ).execute()
            print(f"Empreinte enregistrée pour {matricule} (modèle {id_modele}).")
            return 0

        if arguments.supprimer is not None:
            empreintes = (
                client.table("empreinte")
                .select("id_modele")
                .eq("id_modele", arguments.supprimer)
                .limit(1)
                .execute()
                .data
            )
            if not empreintes:
                print("Aucun lien ne correspond à cet identifiant de modèle.")
                return 1
            capteur.supprimer(arguments.supprimer, arguments.port)
            client.table("empreinte").delete().eq(
                "id_modele", arguments.supprimer
            ).execute()
            print(f"Modèle {arguments.supprimer} supprimé du capteur et de la base.")
            return 0

        print(f"Lecteur prêt sur {arguments.port}. Présentez un doigt.")
        while True:
            id_modele = capteur.attendre_doigt(arguments.port)
            resultat, message, details = enregistrer_pointage(
                source="empreinte",
                id_modele=id_modele,
            )
            matricule = details["matricule"] or "inconnu"
            print(f"{message} — matricule : {matricule}")
            if resultat == "deja_pointe":
                print(
                    f"Premier passage : {details['date']} à "
                    f"{details['heure'][:5]}."
                )
    except KeyboardInterrupt:
        print("\nArrêt du lecteur.")
        return 0
    except APIError as exc:
        if exc.code in {"42P01", "PGRST204", "PGRST205"}:
            print(
                "Les tables du pointage réel sont absentes. "
                "Exécutez schema_pointage.sql dans Supabase.",
                file=sys.stderr,
            )
        else:
            print(
                f"Erreur Supabase (code {exc.code or 'inconnu'}).",
                file=sys.stderr,
            )
        return 1
    except (httpx.HTTPError, RuntimeError, ValueError) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
