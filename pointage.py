from datetime import datetime, time
from typing import Any
from zoneinfo import ZoneInfo

import httpx
from postgrest.exceptions import APIError

from db import obtenir_client
from regles import calculer_statut


FUSEAU = ZoneInfo("Africa/Ouagadougou")


def maintenant() -> datetime:
    """Renvoie l'heure réelle dans le fuseau du Burkina Faso."""
    return datetime.now(FUSEAU)


def enregistrer_pointage(
    source: str,
    id_modele: int | None = None,
    matricule: str | None = None,
) -> tuple[str, str, dict[str, Any]]:
    """Enregistre un passage et son événement, et renvoie son résultat."""
    client = obtenir_client()
    instant = maintenant()
    heure_locale = instant.replace(tzinfo=None)
    matricule_saisi = matricule.strip() if matricule else None
    etudiant = None

    try:
        if id_modele is not None:
            matricule_saisi = None
            empreintes = (
                client.table("empreinte")
                .select("matricule")
                .eq("id_modele", id_modele)
                .limit(1)
                .execute()
                .data
            )
            if empreintes:
                matricule_saisi = empreintes[0]["matricule"]

        if matricule_saisi:
            etudiants = (
                client.table("etudiant")
                .select("matricule,nom,prenom,classe")
                .eq("matricule", matricule_saisi)
                .limit(1)
                .execute()
                .data
            )
            if etudiants:
                etudiant = etudiants[0]

        details: dict[str, Any] = {
            "nom": "",
            "prenom": "",
            "matricule": matricule_saisi or "",
            "date": instant.date().isoformat(),
            "heure": instant.strftime("%H:%M:%S"),
            "seance": "",
            "statut": "",
        }

        if etudiant is None:
            resultat = "inconnu"
            message = "Identification inconnue"
            matricule_evenement = None
        else:
            details.update(
                nom=etudiant["nom"],
                prenom=etudiant["prenom"],
                matricule=etudiant["matricule"],
            )
            matricule_evenement = etudiant["matricule"]
            associations_seances = (
                client.table("seance_classe")
                .select("seance_id")
                .eq("classe", etudiant["classe"])
                .execute()
                .data
            )
            ids_seances = [
                association["seance_id"] for association in associations_seances
            ]
            seances = []
            if ids_seances:
                seances = (
                    client.table("seance")
                    .select("id,intitule,classe,date_seance,heure_debut")
                    .in_("id", ids_seances)
                    .eq("date_seance", instant.date().isoformat())
                    .execute()
                    .data
                )

            seances_ouvertes = []
            for seance in seances:
                debut = datetime.combine(
                    datetime.fromisoformat(str(seance["date_seance"])).date(),
                    time.fromisoformat(str(seance["heure_debut"])),
                )
                statut = calculer_statut(debut, heure_locale)
                if statut is not None:
                    seances_ouvertes.append(
                        (
                            abs((heure_locale - debut).total_seconds()),
                            seance,
                            debut,
                            statut,
                        )
                    )

            if not seances_ouvertes:
                resultat = "refuse"
                message = "Aucune séance ouverte"
            else:
                _, seance, _, statut = min(
                    seances_ouvertes, key=lambda ligne: ligne[0]
                )
                details["seance"] = seance["intitule"]
                details["statut"] = statut

                presences = (
                    client.table("presence")
                    .select("date_pointage,heure,statut")
                    .eq("matricule", etudiant["matricule"])
                    .eq("seance_id", seance["id"])
                    .limit(1)
                    .execute()
                    .data
                )
                if presences:
                    presence_origine = presences[0]
                    resultat = "deja_pointe"
                    message = "Pointage déjà effectué"
                    details["date"] = str(presence_origine["date_pointage"])
                    details["heure"] = str(presence_origine["heure"])
                    details["statut"] = presence_origine["statut"]
                else:
                    heure_pointage = instant.time().replace(tzinfo=None)
                    try:
                        client.table("presence").insert(
                            {
                                "matricule": etudiant["matricule"],
                                "seance_id": seance["id"],
                                "date_pointage": instant.date().isoformat(),
                                "heure": heure_pointage.isoformat(
                                    timespec="seconds"
                                ),
                                "statut": statut,
                                "source": source,
                            }
                        ).execute()
                    except APIError as exc:
                        if exc.code != "23505":
                            raise
                        presence_origine = (
                            client.table("presence")
                            .select("date_pointage,heure,statut")
                            .eq("matricule", etudiant["matricule"])
                            .eq("seance_id", seance["id"])
                            .limit(1)
                            .execute()
                            .data
                        )
                        if not presence_origine:
                            raise
                        resultat = "deja_pointe"
                        message = "Pointage déjà effectué"
                        details["date"] = str(
                            presence_origine[0]["date_pointage"]
                        )
                        details["heure"] = str(presence_origine[0]["heure"])
                        details["statut"] = presence_origine[0]["statut"]
                    else:
                        resultat = "accepte"
                        message = f"Pointage accepté — {statut}"

        message_evenement = message
        if resultat == "deja_pointe":
            message_evenement = (
                f"{message} — premier passage le {details['date']} "
                f"à {details['heure'][:5]}"
            )
        client.table("evenement_pointage").insert(
            {
                "source": source,
                "matricule": matricule_evenement,
                "resultat": resultat,
                "message": message_evenement,
            }
        ).execute()
        return resultat, message, details
    except APIError as exc:
        code = exc.code or ""
        erreur = str(exc).casefold()
        if "seance_classe" in erreur:
            raise RuntimeError(
                "Les séances multi-classes ne sont pas configurées. "
                "Exécutez schema_seance_classes.sql dans Supabase."
            ) from exc
        if code in {"42P01", "42703", "PGRST204", "PGRST205"} or (
            ("empreinte" in erreur or "evenement_pointage" in erreur)
            and ("schema cache" in erreur or "does not exist" in erreur)
        ):
            raise RuntimeError(
                "Les tables du pointage réel sont absentes ou incomplètes. "
                "Exécutez schema_pointage.sql dans Supabase."
            ) from exc
        raise RuntimeError(
            f"Erreur Supabase (code {code or 'inconnu'})."
        ) from exc
    except httpx.HTTPError as exc:
        raise RuntimeError(
            f"Connexion à Supabase impossible : {type(exc).__name__}."
        ) from exc
