"""Moteur de parcours multi-étapes (LotPathRun)."""
from __future__ import annotations

from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from weighing.models import (
    Lot,
    LotPathRun,
    LotPathRunLot,
    LotPathStepRun,
    OrdrePesee,
    StatutLot,
    StatutPathRun,
    StatutStepRun,
    StepBehavior,
    StepFieldType,
    TypeEvenementLot,
    TypeOperation,
    WeighingPathDefinition,
    WeighingPathStepDef,
    WeighingPathStepFieldDef,
    WeighingPathVersion,
    type_operation_allows_multi_lots,
)
from weighing.services.lot_service import LotError, log_lot_event, set_lot_statut


class PathError(LotError):
    pass


def _as_decimal(value) -> Decimal | None:
    if value is None or value == '':
        return None
    try:
        return Decimal(str(value))
    except Exception:
        return None


def _compute_net(tare: Decimal, brut: Decimal) -> Decimal:
    return abs(brut - tare)


@transaction.atomic
def publish_version(version: WeighingPathVersion, user=None) -> WeighingPathVersion:
    if not version.steps.exists():
        raise PathError('Impossible de publier une version sans étapes')
    WeighingPathVersion.objects.filter(path=version.path, is_published=True).exclude(
        pk=version.pk
    ).update(is_published=False, published_at=None)
    version.is_published = True
    version.published_at = timezone.now()
    version.save(update_fields=['is_published', 'published_at'])
    return version


def _resolve_lots(lot=None, lots=None) -> list[Lot]:
    if lots is not None:
        result = list(lots)
    elif lot is not None:
        result = [lot]
    else:
        result = []
    if not result:
        raise PathError('Au moins un lot est requis')
    # Dédupliquer en conservant l’ordre
    seen = set()
    unique = []
    for item in result:
        if item.id in seen:
            continue
        seen.add(item.id)
        unique.append(item)
    return unique


@transaction.atomic
def start_path_run(
    lot: Lot = None,
    path_definition: WeighingPathDefinition = None,
    path_version=None,
    user=None,
    lots=None,
) -> LotPathRun:
    lots_list = _resolve_lots(lot=lot, lots=lots)
    primary = lots_list[0]

    if path_version is None:
        if path_definition is None:
            raise PathError('Path ou version requis')
        path_version = (
            path_definition.versions.filter(is_published=True)
            .order_by('-version_number')
            .first()
        )
        if not path_version:
            raise PathError('Aucune version publiée pour ce parcours')

    path = path_version.path
    type_op = path.type_operation or TypeOperation.RECEPTION

    if not type_operation_allows_multi_lots(type_op) and len(lots_list) > 1:
        raise PathError(
            f'Le type {type_op} n’accepte qu’un seul lot (réception).'
        )

    for linked in lots_list:
        if (linked.type_operation or TypeOperation.RECEPTION) != type_op:
            raise PathError(
                f'Le lot {linked.code} est de type {linked.type_operation}, '
                f'incompatible avec le parcours ({type_op}).'
            )
        if LotPathRun.objects.filter(lot=linked, statut=StatutPathRun.EN_COURS).exists():
            raise PathError(f'Un parcours est déjà en cours sur le lot {linked.code}')
        if LotPathRunLot.objects.filter(
            lot=linked, run__statut=StatutPathRun.EN_COURS
        ).exists():
            raise PathError(f'Le lot {linked.code} est déjà rattaché à un parcours en cours')

    steps = list(path_version.steps.filter(is_active=True).order_by('ordre'))
    if not steps:
        raise PathError('Version sans étapes actives')

    run = LotPathRun.objects.create(
        lot=primary,
        path_version=path_version,
        statut=StatutPathRun.EN_COURS,
        current_step_ordre=steps[0].ordre,
        started_by=user if getattr(user, 'is_authenticated', False) else None,
    )
    for i, linked in enumerate(lots_list, start=1):
        LotPathRunLot.objects.create(run=run, lot=linked, ordre=i)

    for i, step in enumerate(steps):
        LotPathStepRun.objects.create(
            run=run,
            step_def=step,
            statut=StatutStepRun.IN_PROGRESS if i == 0 else StatutStepRun.PENDING,
            started_at=timezone.now() if i == 0 else None,
        )

    for linked in lots_list:
        set_lot_statut(linked, StatutLot.EN_PARCOURS, user=user)
        log_lot_event(
            linked,
            TypeEvenementLot.ETAPE,
            f'Parcours {path_version} démarré',
            user=user,
            metadata={'run_id': str(run.id), 'type_operation': type_op},
        )
    return run


def _linked_lots(run: LotPathRun) -> list[Lot]:
    links = list(run.run_lots.select_related('lot').order_by('ordre'))
    if links:
        return [link.lot for link in links]
    return [run.lot]


def _apply_final_net(run: LotPathRun, user=None) -> None:
    weighing_behaviors = (StepBehavior.PESEE, StepBehavior.PESEE_VALIDATION)
    last_weigh = (
        run.step_runs.filter(
            statut=StatutStepRun.COMPLETED,
            step_def__comportement__in=weighing_behaviors,
            poids_net_kg__isnull=False,
        )
        .select_related('step_def')
        .order_by('-step_def__ordre')
        .first()
    )
    if not last_weigh or last_weigh.poids_net_kg is None:
        return

    net = Decimal(str(last_weigh.poids_net_kg))
    run.poids_net_final_kg = net
    run.save(update_fields=['poids_net_final_kg'])

    path = run.path_version.path
    type_op = path.type_operation or TypeOperation.RECEPTION
    lots = _linked_lots(run)

    # Réception : le net final alimente le lot unique
    if type_op == TypeOperation.RECEPTION and lots:
        primary = lots[0]
        primary.quantite_initiale_kg = net
        primary.quantite_disponible_kg = net
        primary.save(update_fields=['quantite_initiale_kg', 'quantite_disponible_kg', 'updated_at'])
        log_lot_event(
            primary,
            TypeEvenementLot.PESEE,
            f'Quantité lot mise à jour depuis pesée finale : {net} kg',
            user=user,
            metadata={'poids_net_final_kg': str(net), 'run_id': str(run.id)},
        )


def _advance_or_complete(run: LotPathRun, user=None) -> LotPathRun:
    pending = run.step_runs.filter(
        statut__in=[StatutStepRun.PENDING, StatutStepRun.IN_PROGRESS]
    ).select_related('step_def').order_by('step_def__ordre')
    next_step = pending.first()
    if next_step:
        if next_step.statut == StatutStepRun.PENDING:
            next_step.statut = StatutStepRun.IN_PROGRESS
            next_step.started_at = timezone.now()
            next_step.save(update_fields=['statut', 'started_at'])
        run.current_step_ordre = next_step.step_def.ordre
        run.save(update_fields=['current_step_ordre'])
        return run

    _apply_final_net(run, user=user)
    run.statut = StatutPathRun.TERMINE
    run.completed_at = timezone.now()
    run.save(update_fields=['statut', 'completed_at'])

    for linked in _linked_lots(run):
        set_lot_statut(
            linked,
            StatutLot.ELIGIBLE_MAGASIN,
            user=user,
            message='Parcours terminé — éligible magasin',
        )
    return run


def _create_step_fields(step: WeighingPathStepDef, fields) -> None:
    for j, field in enumerate(fields or [], start=1):
        code = (field.get('code') or '').strip()
        label = (field.get('label') or '').strip()
        if not code or not label:
            continue
        WeighingPathStepFieldDef.objects.create(
            step=step,
            ordre=field.get('ordre', j),
            code=code,
            label=label,
            field_type=field.get('field_type', StepFieldType.TEXT),
            obligatoire=bool(field.get('obligatoire', False)),
            placeholder=field.get('placeholder') or '',
            help_text=field.get('help_text') or '',
            config=field.get('config') or {},
            default_value=str(field.get('default_value') or ''),
            is_active=field.get('is_active', True),
        )


def _validate_field_values(step_def: WeighingPathStepDef, field_values: dict) -> dict:
    values = dict(field_values or {})
    cleaned = {}
    for field in step_def.fields.filter(is_active=True).order_by('ordre'):
        raw = values.get(field.code, field.default_value)
        if field.obligatoire and (raw is None or raw == ''):
            raise PathError(f'Champ obligatoire manquant : {field.label}')
        if raw is None or raw == '':
            continue
        if field.field_type == StepFieldType.NUMBER:
            try:
                cleaned[field.code] = float(raw)
            except (TypeError, ValueError):
                raise PathError(f'Valeur numérique invalide pour {field.label}')
        elif field.field_type == StepFieldType.BOOLEAN:
            options = (field.config or {}).get('options') or []
            if options:
                allowed = {str(o.get('value')) for o in options if o.get('value') is not None}
                if str(raw) not in allowed:
                    raise PathError(f'Option invalide pour {field.label}')
                cleaned[field.code] = str(raw)
            else:
                cleaned[field.code] = bool(raw) if not isinstance(raw, str) else raw.lower() in (
                    '1', 'true', 'oui', 'yes'
                )
        elif field.field_type == StepFieldType.SELECT:
            options = (field.config or {}).get('options') or []
            if options:
                allowed = {str(o.get('value')) for o in options if o.get('value') is not None}
                if str(raw) not in allowed:
                    raise PathError(f'Option invalide pour {field.label}')
            cleaned[field.code] = str(raw)
        elif field.field_type == StepFieldType.FILE:
            if isinstance(raw, dict):
                cleaned[field.code] = {
                    'document_id': raw.get('document_id') or raw.get('id'),
                    'nom': raw.get('nom') or raw.get('name') or '',
                }
                if field.obligatoire and not cleaned[field.code]['document_id']:
                    raise PathError(f'Fichier obligatoire manquant : {field.label}')
            else:
                cleaned[field.code] = str(raw)
        else:
            cleaned[field.code] = raw
    return cleaned


def _resolve_dual_weights(
    *,
    poids_tare_kg=None,
    poids_brut_kg=None,
    poids_kg=None,
    ordre_pesee='',
) -> tuple[Decimal | None, Decimal | None, Decimal | None, str]:
    tare = _as_decimal(poids_tare_kg)
    brut = _as_decimal(poids_brut_kg)
    legacy_net = _as_decimal(poids_kg)

    # Compat : ancien client n’envoie que poids_kg (= net) — refusé pour PESEE duale
    if (tare is None or brut is None) and legacy_net is not None and legacy_net > 0:
        # Ne pas inventer tare/brut ; laisser le caller décider
        return tare, brut, legacy_net, ordre_pesee or ''

    if tare is not None and brut is not None:
        if tare < 0 or brut < 0:
            raise PathError('Les poids tare et brut doivent être positifs')
        if tare == 0 and brut == 0:
            raise PathError('Pesée invalide : tare et brut à zéro')
        net = _compute_net(tare, brut)
        order = ordre_pesee or OrdrePesee.TARE_PUIS_BRUT
        if order not in (OrdrePesee.TARE_PUIS_BRUT, OrdrePesee.BRUT_PUIS_TARE):
            order = OrdrePesee.TARE_PUIS_BRUT
        return tare, brut, net, order

    return tare, brut, None, ordre_pesee or ''


@transaction.atomic
def complete_step(
    step_run: LotPathStepRun,
    *,
    user=None,
    observations='',
    validation_ok=None,
    pesee=None,
    skip=False,
    field_values=None,
    poids_kg=None,
    poids_tare_kg=None,
    poids_brut_kg=None,
    ordre_pesee='',
) -> LotPathStepRun:
    run = step_run.run
    if run.statut != StatutPathRun.EN_COURS:
        raise PathError('Parcours non actif')

    step_def = step_run.step_def
    if skip:
        if step_def.obligatoire:
            raise PathError('Étape obligatoire — impossible d\'ignorer')
        step_run.statut = StatutStepRun.SKIPPED
        step_run.completed_at = timezone.now()
        step_run.operateur = user if getattr(user, 'is_authenticated', False) else None
        step_run.observations = observations or step_run.observations
        step_run.save()
        _advance_or_complete(run, user=user)
        return step_run

    cleaned_fields = _validate_field_values(step_def, field_values or {})
    tare, brut, net, order = _resolve_dual_weights(
        poids_tare_kg=poids_tare_kg,
        poids_brut_kg=poids_brut_kg,
        poids_kg=poids_kg,
        ordre_pesee=ordre_pesee,
    )
    has_dual = tare is not None and brut is not None and net is not None
    has_legacy_net = net is not None and not has_dual and poids_kg is not None

    behavior = step_def.comportement
    if behavior in (StepBehavior.PESEE, StepBehavior.PESEE_VALIDATION):
        if not (pesee or step_run.pesee_id or has_dual):
            if has_legacy_net:
                raise PathError(
                    'Pesée duale requise : saisissez la tare et le brut (ordre libre)'
                )
            raise PathError('Pesée requise — capturez tare et brut')

    if behavior in (StepBehavior.VALIDATION, StepBehavior.PESEE_VALIDATION):
        if validation_ok is None:
            raise PathError('Validation requise pour cette étape')
        if validation_ok is False:
            step_run.statut = StatutStepRun.REJECTED
            step_run.validation_ok = False
            step_run.validation_by = user if getattr(user, 'is_authenticated', False) else None
            step_run.validation_at = timezone.now()
            step_run.observations = observations or step_run.observations
            meta = dict(step_run.metadata or {})
            meta['field_values'] = cleaned_fields
            if has_dual:
                step_run.poids_tare_kg = tare
                step_run.poids_brut_kg = brut
                step_run.poids_net_kg = net
                step_run.ordre_pesee = order
                meta['poids_capture_kg'] = str(net)
            step_run.metadata = meta
            step_run.save()
            run.statut = StatutPathRun.BLOQUE
            run.save(update_fields=['statut'])
            return step_run

    if pesee is not None:
        step_run.pesee = pesee
    step_run.statut = StatutStepRun.COMPLETED
    step_run.completed_at = timezone.now()
    step_run.operateur = user if getattr(user, 'is_authenticated', False) else None
    step_run.observations = observations or step_run.observations
    meta = dict(step_run.metadata or {})
    meta['field_values'] = cleaned_fields
    if has_dual:
        step_run.poids_tare_kg = tare
        step_run.poids_brut_kg = brut
        step_run.poids_net_kg = net
        step_run.ordre_pesee = order
        meta['poids_capture_kg'] = str(net)
        meta['poids_tare_kg'] = str(tare)
        meta['poids_brut_kg'] = str(brut)
        meta['ordre_pesee'] = order
    step_run.metadata = meta
    if validation_ok is not None:
        step_run.validation_ok = validation_ok
        step_run.validation_by = user if getattr(user, 'is_authenticated', False) else None
        step_run.validation_at = timezone.now()
    step_run.save()

    log_lot_event(
        run.lot,
        TypeEvenementLot.ETAPE,
        f'Étape {step_def.code} terminée'
        + (f' — net {net} kg' if has_dual else ''),
        user=user,
        metadata={
            'step': step_def.code,
            'run_id': str(run.id),
            'fields': list(cleaned_fields.keys()),
            'poids_net_kg': str(net) if has_dual else None,
        },
    )
    _advance_or_complete(run, user=user)
    return step_run


def create_path_with_first_version(
    *,
    tenant,
    code=None,
    nom,
    description='',
    site=None,
    steps=None,
    type_operation=TypeOperation.RECEPTION,
) -> WeighingPathDefinition:
    from weighing.models import CodeEntityType
    from weighing.services.code_sequence_service import allocate_code

    path_code = (code or '').strip()
    if not path_code:
        path_code = allocate_code(CodeEntityType.PATH, tenant, site)

    for _ in range(5):
        if not WeighingPathDefinition.objects.filter(tenant=tenant, code=path_code).exists():
            break
        path_code = allocate_code(CodeEntityType.PATH, tenant, site)

    op = type_operation or TypeOperation.RECEPTION
    if op not in TypeOperation.values:
        raise PathError(f'Type d’opération invalide : {op}')

    path = WeighingPathDefinition.objects.create(
        tenant=tenant,
        site=site,
        code=path_code,
        nom=nom,
        description=description or '',
        type_operation=op,
    )
    version = WeighingPathVersion.objects.create(path=path, version_number=1)
    for i, step in enumerate(steps or [], start=1):
        step_obj = WeighingPathStepDef.objects.create(
            version=version,
            ordre=step.get('ordre', i),
            code=step['code'],
            nom=step['nom'],
            comportement=step.get('comportement', StepBehavior.SUIVI),
            obligatoire=step.get('obligatoire', True),
        )
        _create_step_fields(step_obj, step.get('fields') or [])
    return path
