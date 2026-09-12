# Génération de Code Unique pour les Ponts Bascule

## Vue d'ensemble

Le code unique des ponts bascule est maintenant **généré automatiquement par le serveur** au moment de l'enregistrement, et **ne peut pas être modifié** après création.

## Spécifications

### Format du Code
- **Type** : Numéro entier unique
- **Longueur** : 6 à 8 chiffres (recommandé)
- **Exemples** : `123456`, `78901234`, `45678901`

### Génération
1. **Moment** : Au moment de la création du pont bascule
2. **Responsabilité** : Le serveur Django
3. **Algorithme** : Numéro aléatoire unique vérifié en base de données

### Contraintes
- **Unicité** : Chaque code doit être unique dans toute la base de données
- **Immutabilité** : Le code ne peut pas être modifié après création
- **Validation** : Vérification de l'unicité avant sauvegarde

## Implémentation Backend

### Modèle Django
```python
class PontBascule(models.Model):
    code = models.CharField(max_length=10, unique=True, editable=False)
    # ... autres champs
```

### Génération du Code
```python
import random
import string

def generate_unique_code():
    """Génère un code unique de 6 chiffres"""
    while True:
        # Générer un code de 6 chiffres
        code = ''.join(random.choices(string.digits, k=6))
        
        # Vérifier l'unicité
        if not PontBascule.objects.filter(code=code).exists():
            return code

# Dans le serializer ou la vue
def create(self, validated_data):
    # Générer le code unique
    validated_data['code'] = generate_unique_code()
    
    # Créer le pont bascule
    pont_bascule = PontBascule.objects.create(**validated_data)
    return pont_bascule
```

### Validation
```python
def validate_code_uniqueness(code):
    """Valide l'unicité du code"""
    if PontBascule.objects.filter(code=code).exists():
        raise ValidationError("Ce code existe déjà")
    return code
```

## API Endpoints

### Création d'un Pont Bascule
```http
POST /api/ponts-bascule/
Content-Type: application/json

{
    "name": "Pont Principal",
    "tenantId": "1",
    "siteId": "2",
    "status": "active",
    "location": "Zone d'entrée",
    "description": "Pont principal du site",
    "isDefault": true,
    "scaleAgentConfig": {...},
    "networkConfig": {...},
    "securityConfig": {...}
}
```

**Réponse** :
```json
{
    "id": "uuid-123",
    "code": "123456",
    "name": "Pont Principal",
    "tenantId": "1",
    "siteId": "2",
    "status": "active",
    "location": "Zone d'entrée",
    "description": "Pont principal du site",
    "isDefault": true,
    "scaleAgentConfig": {...},
    "networkConfig": {...},
    "securityConfig": {...},
    "created_at": "2025-08-26T10:00:00Z",
    "updated_at": "2025-08-26T10:00:00Z"
}
```

### Mise à Jour d'un Pont Bascule
```http
PATCH /api/ponts-bascule/{id}/
Content-Type: application/json

{
    "name": "Pont Principal Modifié",
    "location": "Nouvelle zone"
}
```

**Note** : Le champ `code` n'est pas modifiable et sera ignoré.

## Sécurité

### Protection contre la Collision
- **Vérification d'unicité** avant sauvegarde
- **Retry automatique** en cas de collision (rare)
- **Logs** de toutes les tentatives de génération

### Validation
- **Format** : Seuls les chiffres sont autorisés
- **Longueur** : Entre 6 et 10 caractères
- **Unicité** : Vérification en base de données

## Migration de Base de Données

Si vous avez des ponts bascule existants sans code :

```python
# Migration Django
from django.db import migrations
import random
import string

def generate_codes_for_existing_ponts(apps, schema_editor):
    PontBascule = apps.get_model('weighing', 'PontBascule')
    
    for pont in PontBascule.objects.filter(code=''):
        # Générer un code unique
        while True:
            code = ''.join(random.choices(string.digits, k=6))
            if not PontBascule.objects.filter(code=code).exists():
                pont.code = code
                pont.save()
                break

class Migration(migrations.Migration):
    dependencies = [
        ('weighing', '0001_initial'),
    ]
    
    operations = [
        migrations.RunPython(generate_codes_for_existing_ponts),
    ]
```

## Tests

### Tests Unitaires
```python
def test_code_uniqueness():
    """Test que chaque code est unique"""
    pont1 = PontBascule.objects.create(name="Pont 1", ...)
    pont2 = PontBascule.objects.create(name="Pont 2", ...)
    
    assert pont1.code != pont2.code
    assert len(pont1.code) == 6
    assert pont1.code.isdigit()

def test_code_immutability():
    """Test que le code ne peut pas être modifié"""
    pont = PontBascule.objects.create(name="Pont Test", ...)
    original_code = pont.code
    
    pont.name = "Pont Modifié"
    pont.save()
    
    # Le code ne doit pas changer
    assert pont.code == original_code
```

## Conclusion

Cette approche garantit :
- **Unicité** des codes
- **Sécurité** contre les modifications non autorisées
- **Simplicité** pour les utilisateurs
- **Traçabilité** complète des codes générés
