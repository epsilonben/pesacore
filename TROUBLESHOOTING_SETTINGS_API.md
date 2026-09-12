# 🔧 Guide de dépannage - API PbSettings

## Problème : Erreur 404 sur `/api/v1/settings/settings/bulk_save/`

### Symptômes
```
Failed to load resource: the server responded with a status of 404 (Not Found)
❌ bulkSaveSettings: Erreur = SyntaxError: Unexpected token '<', "<!DOCTYPE "... is not valid JSON
```

### Solutions étape par étape

#### 1. Vérifier que Docker est en cours d'exécution
```bash
docker --version
docker-compose --version
```

#### 2. Démarrer les services
```bash
docker-compose up -d
```

#### 3. Vérifier que les conteneurs sont en cours d'exécution
```bash
docker-compose ps
```
Vous devriez voir :
- `web` (port 8000)
- `db` (port 5432)
- `frontend` (port 3000)

#### 4. Appliquer les migrations
```bash
./backend/run_migrations.sh
```

#### 5. Vérifier que l'app settings est bien installée
```bash
docker-compose exec web python manage.py shell
```
Dans le shell Python :
```python
from django.apps import apps
print([app.name for app in apps.get_app_configs()])
# Vous devriez voir 'settings' dans la liste
```

#### 6. Tester l'API directement
```bash
# Test de connectivité
curl http://localhost:8000/health/

# Test de l'endpoint settings
curl http://localhost:8000/api/v1/settings/settings/

# Test de l'endpoint bulk-save
curl -X POST http://localhost:8000/api/v1/settings/settings/bulk-save/ \
  -H "Content-Type: application/json" \
  -d '{"settings": {"test": "value"}}'
```

#### 7. Vérifier les URLs Django
```bash
docker-compose exec web python manage.py show_urls | grep settings
```

#### 8. Vérifier les logs du serveur
```bash
docker-compose logs web
```

### URLs correctes

Les URLs générées par Django REST Framework sont :
- `GET /api/v1/settings/settings/` - Liste des paramètres
- `POST /api/v1/settings/settings/bulk-save/` - Sauvegarde en lot
- `GET /api/v1/settings/settings/by-tab/?tab=general` - Par onglet
- `POST /api/v1/settings/settings/save-tab/` - Sauvegarde par onglet

**Note importante :** Django REST Framework convertit automatiquement les underscores en tirets dans les URLs.

### Test avec le script Python
```bash
python quick_test_api.py
```

### Test avec PowerShell (Windows)
```powershell
.\diagnose_settings_api.ps1
```

### Vérification en base de données
```bash
docker-compose exec db psql -U pont_bascule -d pont_bascule -c "SELECT * FROM pb_settings;"
```

### Redémarrage complet
Si rien ne fonctionne :
```bash
docker-compose down
docker-compose up -d
./backend/run_migrations.sh
```

### Vérification finale
1. Aller sur http://localhost:3000
2. Se connecter
3. Aller dans Paramètres > Général
4. Modifier un champ
5. Cliquer sur "Sauvegarder les modifications"
6. Vérifier le message de succès
