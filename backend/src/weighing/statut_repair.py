"""Corrige les pesées en attente dont le 1er poids a été mis dans tare."""

from decimal import Decimal

TERMINAL_STATUTS = {
    'COMPLETEE',
    'ANNULEE',
    'REFOULEE',
    'ACHEVEE',
}

STATUT_DISPLAY = {
    'EN_COURS': 'En cours',
    'EN_ATTENTE_TARE': 'En attente de tare',
    'BRUT_ENREGISTRE': 'Brut enregistré',
    'TARE_ENREGISTREE': 'Tare enregistrée',
    'COMPLETEE': 'Complétée',
    'ANNULEE': 'Annulée',
    'REFOULEE': 'Refoulée',
    'ACHEVEE': 'Achevée',
}


def _has_weight(value) -> bool:
    if value is None:
        return False
    try:
        return Decimal(str(value)) > 0
    except Exception:
        return False


def _has_quality(pesee) -> bool:
    if getattr(pesee, 'agent_analyse_qualite_id', None):
        return True
    try:
        analyse = pesee.analyse_qualite
        return analyse is not None
    except Exception:
        return False


def _pending_statut(pesee) -> str:
    if _has_quality(pesee):
        return 'EN_ATTENTE_TARE'
    return 'BRUT_ENREGISTRE'


def compute_effective_statut(pesee) -> str:
    """Statut métier d'après les poids, pas seulement le champ `statut`."""
    statut = getattr(pesee, 'statut', None) or ''
    if statut in TERMINAL_STATUTS:
        return statut

    has_brut = _has_weight(getattr(pesee, 'poids_brut', None))
    has_tare = _has_weight(getattr(pesee, 'poids_tare', None))

    if has_brut and not has_tare:
        if statut == 'EN_ATTENTE_TARE' or _has_quality(pesee):
            return 'EN_ATTENTE_TARE'
        return 'BRUT_ENREGISTRE'

    if has_tare and not has_brut:
        # 1er poids mal placé dans tare : c'est un brut, pas une tare inversée
        if statut == 'EN_ATTENTE_TARE' or _has_quality(pesee):
            return 'EN_ATTENTE_TARE'
        return 'BRUT_ENREGISTRE'

    return statut


def apply_effective_statut_to_representation(representation: dict, instance) -> dict:
    effective = compute_effective_statut(instance)
    representation['statut'] = effective
    representation['statut_display'] = STATUT_DISPLAY.get(effective, effective)
    return representation


def repair_pending_pesees_statuts(queryset=None, dry_run: bool = False) -> dict:
    """
    Rétablit les pesées en cours dont le 1er poids a été enregistré dans tare.

    - brut sans tare, statut TARE_ENREGISTREE / processus inversé
      → BRUT_ENREGISTRE (ou EN_ATTENTE_TARE) + processus standard
    - tare sans brut (y compris processus inversé à tort)
      → copie tare → brut, vide tare, processus standard
    """
    from .models import Pesee

    qs = queryset if queryset is not None else Pesee.objects.all()
    qs = qs.exclude(statut__in=TERMINAL_STATUTS)
    try:
        qs = qs.select_related('analyse_qualite')
    except Exception:
        pass

    restored_brut = 0
    restored_attente = 0
    swapped = 0
    skipped = 0
    details = []

    for pesee in qs.iterator():
        has_brut = _has_weight(pesee.poids_brut)
        has_tare = _has_weight(pesee.poids_tare)
        processus = pesee.processus or 'standard'
        fields = ['statut']
        action = None
        new_statut = pesee.statut

        if has_brut and not has_tare:
            if pesee.statut not in ('TARE_ENREGISTREE', 'EN_COURS') and processus != 'inverted':
                skipped += 1
                continue
            new_statut = _pending_statut(pesee)
            if processus == 'inverted':
                pesee.processus = 'standard'
                fields.append('processus')
            action = 'restore'
        elif has_tare and not has_brut:
            # Ne pas toucher aux vraies pesées inversées (1er poids = tare à vide)
            if processus == 'inverted':
                skipped += 1
                continue
            pesee.poids_brut = pesee.poids_tare
            pesee.poids_tare = None
            pesee.poids_net = None
            pesee.processus = 'standard'
            new_statut = _pending_statut(pesee)
            fields.extend(['poids_brut', 'poids_tare', 'poids_net', 'processus'])
            action = 'swap'
        else:
            skipped += 1
            continue

        details.append({
            'id': pesee.id,
            'reference': pesee.reference,
            'from': pesee.statut,
            'to': new_statut,
            'action': action,
        })

        if not dry_run:
            pesee.statut = new_statut
            pesee.save(update_fields=fields)

        if action == 'swap':
            swapped += 1
        if new_statut == 'EN_ATTENTE_TARE':
            restored_attente += 1
        else:
            restored_brut += 1

    return {
        'restored_brut': restored_brut,
        'restored_attente_tare': restored_attente,
        'swapped_tare_to_brut': swapped,
        'skipped': skipped,
        'total': restored_brut + restored_attente,
        'details': details,
        'dry_run': dry_run,
    }


def _vehicle_tare_reference(pesee):
    """Tare de référence du camion (moyenne, théorique, ou médiane des pesées terminées)."""
    camion = getattr(pesee, 'camion', None)
    if camion:
        for attr in ('poids_tare_moyen', 'tare_theorique'):
            val = getattr(camion, attr, None)
            if _has_weight(val):
                return Decimal(str(val)), attr

        from .models import Pesee

        tares = [
            Decimal(str(value))
            for value in Pesee.objects.filter(
                camion=camion,
                statut__in=('COMPLETEE', 'ACHEVEE'),
            ).exclude(poids_tare__isnull=True).values_list('poids_tare', flat=True)[:80]
            if _has_weight(value)
        ]
        if tares:
            tares.sort()
            return tares[len(tares) // 2], 'median_camion'

    return None, None


def _looks_like_vehicle_tare(pesee, tolerance: float = 0.25) -> bool:
    brut = getattr(pesee, 'poids_brut', None)
    if not _has_weight(brut):
        return False
    reference, _source = _vehicle_tare_reference(pesee)
    if reference is None or reference <= 0:
        return False
    brut_dec = Decimal(str(brut))
    delta = abs(brut_dec - reference) / reference
    return delta <= Decimal(str(tolerance))


def restore_inverted_pesees(
    *,
    ids=None,
    references=None,
    auto: bool = False,
    dry_run: bool = True,
    tolerance: float = 0.25,
) -> dict:
    """
    Rétablit les pesées inversées dont le 1er poids (tare) a été déplacé dans brut.

    Candidats : pesées en cours, parcours standard, brut sans tare.
    --auto ne rétablit que si le brut ressemble à la tare du camion.
    """
    from .models import Pesee

    qs = Pesee.objects.exclude(statut__in=TERMINAL_STATUTS).select_related('camion')
    try:
        qs = qs.select_related('analyse_qualite')
    except Exception:
        pass

    if ids:
        qs = qs.filter(id__in=ids)
    if references:
        qs = qs.filter(reference__in=references)

    restored = 0
    skipped = 0
    details = []

    for pesee in qs.iterator():
        has_brut = _has_weight(pesee.poids_brut)
        has_tare = _has_weight(pesee.poids_tare)
        if not has_brut or has_tare:
            skipped += 1
            continue
        if (pesee.processus or 'standard') == 'inverted':
            skipped += 1
            continue

        reference, source = _vehicle_tare_reference(pesee)
        likely = _looks_like_vehicle_tare(pesee, tolerance)
        if auto and not likely:
            skipped += 1
            continue
        if not ids and not references and not auto:
            details.append({
                'id': pesee.id,
                'reference': pesee.reference,
                'poids_brut': str(pesee.poids_brut),
                'tare_reference': str(reference) if reference is not None else None,
                'tare_source': source,
                'likely_inverted': likely,
                'action': 'candidate',
            })
            continue

        new_statut = 'TARE_ENREGISTREE'
        details.append({
            'id': pesee.id,
            'reference': pesee.reference,
            'from': pesee.statut,
            'to': new_statut,
            'poids_brut': str(pesee.poids_brut),
            'tare_reference': str(reference) if reference is not None else None,
            'tare_source': source,
            'likely_inverted': likely,
            'action': 'restore_inverted',
        })

        if not dry_run:
            pesee.poids_tare = pesee.poids_brut
            pesee.poids_brut = None
            pesee.poids_net = None
            pesee.processus = 'inverted'
            pesee.statut = new_statut
            pesee.save(update_fields=[
                'poids_brut', 'poids_tare', 'poids_net', 'processus', 'statut',
            ])
        restored += 1

    return {
        'restored': restored,
        'skipped': skipped,
        'candidates': sum(1 for item in details if item.get('action') == 'candidate'),
        'likely': sum(1 for item in details if item.get('likely_inverted')),
        'details': details,
        'dry_run': dry_run,
        'auto': auto,
    }
