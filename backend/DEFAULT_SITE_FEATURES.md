# Fonctionnalités de Site par Défaut

## Vue d'ensemble

Ce document décrit les nouvelles fonctionnalités implémentées pour gérer les sites par défaut des utilisateurs dans le système Pont Bascule.

## Principe Fondamental

**Un utilisateur ne peut avoir qu'un seul site par défaut à la fois.**

## Modifications Apportées

### 1. Modèle UserSiteAssignment

- **Nouveau champ** : `is_default` (BooleanField)
- **Logique automatique** : Lorsqu'un site est défini comme par défaut, tous les autres sites par défaut de l'utilisateur sont automatiquement désactivés
- **Index optimisé** : Ajout d'un index sur `(user, is_default)` pour optimiser les requêtes

### 2. Sérialiseur SiteAssignmentSerializer

- **Nouveau champ** : `is_default` (BooleanField, optionnel, défaut: False)
- **Validation** : Le champ est automatiquement validé lors de la création/mise à jour

### 3. Vue assign_user_to_site

- **Gestion du site par défaut** : La vue prend maintenant en compte le paramètre `is_default`
- **Logique automatique** : La logique de désactivation des autres sites par défaut est gérée au niveau du modèle

### 4. Nouvelle Vue set_default_site

- **Endpoint** : `POST /api/v1/sites/set-default-site/{user_id}/{site_id}/`
- **Fonctionnalité** : Permet de définir un site comme site par défaut pour un utilisateur
- **Sécurité** : Vérifie que l'utilisateur a accès au site avant de le définir comme par défaut

### 5. Adaptateur UserSiteAdapter

- **Mise à jour** : Toutes les méthodes gèrent maintenant le champ `is_default`
- **Compatibilité** : Maintient la compatibilité avec l'ancien système

## API Endpoints

### Assigner un utilisateur à un site avec site par défaut

```http
POST /api/v1/sites/assign-user/
Content-Type: application/json
Authorization: Bearer <token>

{
  "user_id": 123,
  "site_id": 456,
  "role_on_site": "OPERATEUR",
  "is_default": true
}
```

### Définir un site comme site par défaut

```http
POST /api/v1/sites/set-default-site/123/456/
Authorization: Bearer <token>
```

## Logique de Fonctionnement

### 1. Création d'une assignation avec is_default=True

```python
# Lors de la sauvegarde, le modèle vérifie automatiquement
if self.is_default and self.is_active:
    # Désactiver tous les autres sites par défaut pour cet utilisateur
    UserSiteAssignment.objects.filter(
        user=self.user,
        is_default=True,
        is_active=True
    ).exclude(id=self.id).update(is_default=False)
```

### 2. Mise à jour d'une assignation existante

- Si `is_default` passe de `False` à `True`, les autres sites par défaut sont automatiquement désactivés
- Si `is_default` passe de `True` à `False`, aucun autre site n'est affecté

### 3. Gestion des erreurs

- **Validation** : Vérification que l'utilisateur a accès au site avant de le définir comme par défaut
- **Cohérence** : Garantie qu'il n'y a jamais plus d'un site par défaut par utilisateur

## Migration

### Fichier de migration

```python
# 0004_add_is_default_to_usersiteassignment.py
migrations.AddField(
    model_name='usersiteassignment',
    name='is_default',
    field=models.BooleanField(
        default=False,
        help_text='Indique si c\'est le site par défaut pour l\'utilisateur'
    ),
),
migrations.AddIndex(
    model_name='usersiteassignment',
    index=models.Index(fields=['user', 'is_default'], name='user_site_assignments_user_is_default_idx'),
),
```

### Application de la migration

```bash
python manage.py migrate administration
```

## Tests

### Script de test

Un script de test est disponible : `test_default_site_logic.py`

```bash
cd backend
python test_default_site_logic.py
```

### Tests effectués

1. **Création d'une première assignation par défaut**
2. **Création d'une deuxième assignation par défaut** (vérification que la première est désactivée)
3. **Modification d'une assignation existante** (vérification de la cohérence)

## Sécurité

- **Permissions** : Seuls les administrateurs peuvent assigner des sites et définir des sites par défaut
- **Validation** : Vérification que l'utilisateur a accès au site avant de le définir comme par défaut
- **Audit** : Toutes les modifications sont tracées dans les logs

## Performance

- **Index optimisé** : Index sur `(user, is_default)` pour les requêtes fréquentes
- **Logique au niveau modèle** : La logique de désactivation est gérée au niveau de la base de données
- **Requêtes optimisées** : Utilisation de `update()` pour les modifications en lot

## Compatibilité

- **Rétrocompatible** : Les anciennes assignations continuent de fonctionner
- **Migration automatique** : Le champ `is_default` est automatiquement défini à `False` pour les anciennes assignations
- **API existante** : Les endpoints existants continuent de fonctionner

## Utilisation Frontend

### Dans UserAssignment.tsx

```typescript
const handleAssignUser = async (
  siteId: number, 
  roleId: string, 
  sessionType: 'PERMANENTE' | 'TEMPORAIRE', 
  isDefault: boolean, 
  startDate?: string, 
  endDate?: string
) => {
  // ... logique d'attribution
};
```

### Dans AssignSiteModal.tsx

```typescript
const [isDefault, setIsDefault] = useState(false);

// Le modal inclut maintenant une checkbox pour le site par défaut
<input
  type="checkbox"
  id="is_default"
  checked={isDefault}
  onChange={(e) => setIsDefault(e.target.checked)}
/>
```

## Maintenance

### Vérification de la cohérence

```python
# Script pour vérifier la cohérence des sites par défaut
from administration.models import UserSiteAssignment

# Trouver les utilisateurs avec plusieurs sites par défaut
users_with_multiple_defaults = UserSiteAssignment.objects.values('user').annotate(
    default_count=models.Count('is_default', filter=models.Q(is_default=True))
).filter(default_count__gt=1)

for user_data in users_with_multiple_defaults:
    user_id = user_data['user']
    print(f"Utilisateur {user_id} a {user_data['default_count']} sites par défaut")
```

### Nettoyage des données

```python
# Script pour nettoyer les données incohérentes
from administration.models import UserSiteAssignment

# Pour chaque utilisateur, garder seulement le premier site par défaut
for user_id in UserSiteAssignment.objects.filter(is_default=True).values_list('user', flat=True).distinct():
    default_assignments = UserSiteAssignment.objects.filter(
        user_id=user_id, 
        is_default=True
    ).order_by('created_at')
    
    if default_assignments.count() > 1:
        # Garder le premier, désactiver les autres
        first_default = default_assignments.first()
        default_assignments.exclude(id=first_default.id).update(is_default=False)
        print(f"Utilisateur {user_id}: {default_assignments.count() - 1} sites par défaut désactivés")
```
