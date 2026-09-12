# Bulk rebrand: pesago -> pesacore (case-aware)
from pathlib import Path

ROOT = Path(r'c:\Users\EPSILON\Desktop\dev\pesago')
SKIP_DIRS = {
    'node_modules', '.git', 'dist', 'build', '__pycache__', '.venv', 'venv',
    'typedoc', 'coverage', '.next', 'staticfiles'
}
SKIP_SUFFIXES = {
    '.png', '.jpg', '.jpeg', '.gif', '.webp', '.ico', '.woff', '.woff2',
    '.ttf', '.eot', '.pdf', '.zip', '.pyc'
}
TEXT_SUFFIXES = {
    '.ts', '.tsx', '.js', '.jsx', '.json', '.md', '.html', '.css', '.scss',
    '.yml', '.yaml', '.env', '.txt', '.svg', '.sh', '.ps1', '.py', '.toml',
    '.ini', '.cfg', '.xml', '.example', '.conf'
}

REPLACEMENTS = [
    ('pesago.app', 'pesacore.app'),
    ('Pesago.app', 'Pesacore.app'),
    ('PESAGO.APP', 'PESACORE.APP'),
    ('pesago-frontend', 'pesacore-frontend'),
    ('logo-pesago', 'logo-pesacore'),
    ('pesago-logo', 'pesacore-logo'),
    ('.logo-pesago', '.logo-pesacore'),
    ('ScaleAgentPesago', 'ScaleAgentPesacore'),
    ('PESAGO_MAIN', 'PESACORE_MAIN'),
    ('PESAGO_ABJ', 'PESACORE_ABJ'),
    ('PB-PESAGO', 'PB-PESACORE'),
    ('PESAGO', 'PESACORE'),
    ('Pesago', 'Pesacore'),
    ('pesago', 'pesacore'),
]

changed_files = []
for path in ROOT.rglob('*'):
    if not path.is_file():
        continue
    if any(part in SKIP_DIRS for part in path.parts):
        continue
    if path.suffix.lower() in SKIP_SUFFIXES:
        continue
    if path.suffix.lower() not in TEXT_SUFFIXES and path.name not in {
        'Dockerfile', 'Makefile', '.env', '.env.development', '.env.production',
        '.env.example', 'env.example', 'docker-compose.yml'
    } and not path.name.startswith('.env'):
        if path.suffix:
            continue

    try:
        text = path.read_text(encoding='utf-8')
    except Exception:
        try:
            text = path.read_text(encoding='latin-1')
        except Exception:
            continue

    # Do not rewrite this helper script itself mid-run in a confusing way
    if path.name in {'rebrand_pesacore.py', 'process_pesacore_logos.py'}:
        continue

    original = text
    for old, new in REPLACEMENTS:
        text = text.replace(old, new)

    if text != original:
        path.write_text(text, encoding='utf-8')
        changed_files.append(str(path.relative_to(ROOT)))

print(f'Updated {len(changed_files)} files')
for f in changed_files:
    print(' -', f)
