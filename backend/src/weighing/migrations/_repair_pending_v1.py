from decimal import Decimal, InvalidOperation

from django.core.exceptions import ObjectDoesNotExist


TERMINAL_STATUTS = {
    "COMPLETEE",
    "ANNULEE",
    "REFOULEE",
    "ACHEVEE",
}


def has_weight(value):
    if value is None:
        return False

    try:
        return Decimal(str(value)) > 0
    except (InvalidOperation, ValueError, TypeError):
        return False


def has_quality(pesee):
    if getattr(pesee, "agent_analyse_qualite_id", None):
        return True

    try:
        analyse = getattr(pesee, "analyse_qualite", None)
        return analyse is not None
    except ObjectDoesNotExist:
        return False


def pending_statut(pesee):
    if has_quality(pesee):
        return "EN_ATTENTE_TARE"

    return "BRUT_ENREGISTRE"


def repair_pending_statuts(apps, schema_editor):
    """
    Réparation historique des pesées en attente.

    Utilise exclusivement le modèle disponible
    au moment de l'exécution de la migration.
    """

    Pesee = apps.get_model("weighing", "Pesee")
    db_alias = schema_editor.connection.alias

    queryset = (
        Pesee.objects.using(db_alias)
        .exclude(statut__in=TERMINAL_STATUTS)
    )

    for pesee in queryset.iterator(chunk_size=500):

        has_brut = has_weight(pesee.poids_brut)
        has_tare = has_weight(pesee.poids_tare)

        processus = pesee.processus or "standard"

        updates = {}

        # Poids brut enregistré sans tare
        if has_brut and not has_tare:

            if (
                pesee.statut not in (
                    "TARE_ENREGISTREE",
                    "EN_COURS",
                )
                and processus != "inverted"
            ):
                continue

            updates["statut"] = pending_statut(pesee)

            if processus == "inverted":
                updates["processus"] = "standard"

        # Premier poids enregistré par erreur dans la tare
        elif has_tare and not has_brut:

            # Préserver les vraies pesées inversées
            if processus == "inverted":
                continue

            updates.update({
                "poids_brut": pesee.poids_tare,
                "poids_tare": None,
                "poids_net": None,
                "processus": "standard",
                "statut": pending_statut(pesee),
            })

        else:
            continue

        if updates:
            (
                Pesee.objects.using(db_alias)
                .filter(pk=pesee.pk)
                .update(**updates)
            )