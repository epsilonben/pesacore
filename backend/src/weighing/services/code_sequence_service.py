"""Génération atomique de codes métier (lot, dossier, facture, transfert)."""
from __future__ import annotations

from django.db import transaction

from weighing.models import CodeEntityType, CodeSequenceConfig, CodeSequenceCounter


DEFAULTS = {
    CodeEntityType.LOT: ('LOT', '{PREFIX}-{YYYY}-{SEQ:4}'),
    CodeEntityType.DOSSIER: ('DOS', '{PREFIX}-{YYYY}-{SEQ:4}'),
    CodeEntityType.FACTURE: ('FAC', '{PREFIX}-{YYYY}-{SEQ:4}'),
    CodeEntityType.TRANSFERT: ('TRF', '{PREFIX}-{YYYY}-{SEQ:4}'),
    CodeEntityType.PATH: ('PAR', '{TENANT}-{SITE}-PAR-{SEQ:4}'),
}


def get_or_create_config(entity_type: str, tenant, site=None) -> CodeSequenceConfig:
    if site is not None:
        cfg = CodeSequenceConfig.objects.filter(
            entity_type=entity_type, tenant=tenant, site=site, is_active=True
        ).first()
        if cfg:
            return cfg
    cfg = CodeSequenceConfig.objects.filter(
        entity_type=entity_type, tenant=tenant, site__isnull=True, is_active=True
    ).first()
    if cfg:
        return cfg

    prefix, pattern = DEFAULTS.get(entity_type, ('COD', '{PREFIX}-{YYYY}-{SEQ:4}'))
    cfg, _ = CodeSequenceConfig.objects.get_or_create(
        entity_type=entity_type,
        tenant=tenant,
        site=None,
        defaults={
            'prefix': prefix,
            'format_pattern': pattern,
            'reset_yearly': True,
            'is_active': True,
        },
    )
    return cfg


@transaction.atomic
def allocate_code(entity_type: str, tenant, site=None, when=None) -> str:
    config = get_or_create_config(entity_type, tenant, site)
    return CodeSequenceCounter.allocate(config, when=when, tenant=tenant, site=site)
