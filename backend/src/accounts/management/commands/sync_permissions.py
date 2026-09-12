"""
Synchronise les permissions applicatives dans la table permissions.
"""
from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import Permission
from accounts.permission_views import ALL_FRONTEND_PERMISSION_CODES


def infer_category(code: str) -> str:
    prefix = code.split('.')[0]
    mapping = {
        'access': 'ACCESS',
        'user_management': 'USER_MANAGEMENT',
        'user_tenant_management': 'USER_MANAGEMENT',
        'system_config': 'SYSTEM_CONFIG',
        'settings': 'SYSTEM_CONFIG',
        'weighing': 'WEIGHING',
        'quality_analysis': 'QUALITY_ANALYSIS',
        'ticket_generation': 'TICKET_GENERATION',
        'rejection': 'REJECTION',
        'stock': 'STOCK_MANAGEMENT',
        'store': 'STOCK_MANAGEMENT',
        'permission_management': 'ACCESS',
        'statistics': 'STATISTICS_REPORTS',
        'export': 'EXPORT',
        'multi_site': 'MULTI_SITE',
        'tenant_management': 'MULTI_SITE',
        'site_management': 'MULTI_SITE',
        'tenant_invitation': 'USER_MANAGEMENT',
        'audit': 'AUDIT',
    }
    return mapping.get(prefix, 'ACCESS')


def infer_access_level(code: str) -> str:
    if any(token in code for token in ('.delete', '.block', '.manage', '.assign')):
        return 'admin'
    if any(token in code for token in ('.create', '.edit', '.update', '.complete', '.approve', '.export', '.print', '.email')):
        return 'write'
    return 'read'


def build_display_name(code: str) -> str:
    return code.replace('.', ' — ').replace('_', ' ').title()


class Command(BaseCommand):
    help = 'Crée ou met à jour les permissions standard de la plateforme'

    def handle(self, *args, **options):
        created = 0
        updated = 0

        with transaction.atomic():
            for code in ALL_FRONTEND_PERMISSION_CODES:
                permission, was_created = Permission.objects.update_or_create(
                    name=code,
                    defaults={
                        'display_name': build_display_name(code),
                        'description': f'Permission {code}',
                        'category': infer_category(code),
                        'default_access_level': infer_access_level(code),
                        'is_active': True,
                    },
                )
                if was_created:
                    created += 1
                else:
                    updated += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Synchronisation terminée: {created} créée(s), {updated} mise(s) à jour, '
                f'{Permission.objects.count()} au total.'
            )
        )
