from django.core.management.base import BaseCommand
from django.urls import get_resolver


def _perm_names(view, callback):
    initkwargs = getattr(callback, 'initkwargs', {}) or {}
    classes = initkwargs.get('permission_classes')
    if not classes and view is not None:
        classes = getattr(view, 'permission_classes', None) or []
    if not classes:
        from rest_framework.settings import api_settings
        classes = api_settings.DEFAULT_PERMISSION_CLASSES
        return [getattr(item, '__name__', str(item)) + '(default)' for item in classes]
    return [getattr(item, '__name__', str(item)) for item in classes]


def walk(patterns, prefix=''):
    rows = []
    for pattern in patterns:
        if hasattr(pattern, 'url_patterns'):
            rows.extend(walk(pattern.url_patterns, prefix + str(pattern.pattern)))
            continue
        callback = pattern.callback
        view = getattr(callback, 'cls', None) or getattr(callback, 'view_class', None)
        name = getattr(view, '__name__', None) or getattr(callback, '__name__', str(callback))
        perms = _perm_names(view, callback) or ['IsAuthenticated(default)']
        rows.append((f'{prefix}{pattern.pattern}', name, ','.join(perms)))
    return rows


class Command(BaseCommand):
    help = 'Liste les routes API et leurs permission_classes déclarées.'

    def handle(self, *args, **options):
        for path, name, perms in walk(get_resolver().url_patterns):
            self.stdout.write(f'{path}\t{name}\t{perms}')
