# 🎯 **Plan d'Uniformisation des Endpoints d'Assignation de Sites**

## 📋 **État Actuel - Problèmes Identifiés**

### ❌ **Endpoints Redondants**
- **90 endpoints** analysés avec des doublons
- **2 apps** gèrent les assignations : `sitesmgmt` et `administration`
- **Noms incohérents** pour des fonctionnalités similaires
- **Structure d'URLs** non standardisée

### 🚨 **Conflits Identifiés**

#### 1. **Assignation d'utilisateurs**
```
❌ api/v1/sites/assign-user/                    (sitesmgmt)
❌ api/v1/auth/users/{user_id}/assign-site/     (administration)
❌ api/v1/auth/users/{user_id}/assignments/assign-site/ (administration)
```

#### 2. **Suppression d'assignations**
```
❌ api/v1/sites/remove-user/{user_id}/{site_id}/     (sitesmgmt)
❌ api/v1/auth/users/{user_id}/assignments/{pk}/remove/ (administration)
```

#### 3. **Gestion des sites par défaut**
```
❌ api/v1/sites/set-default/                           (sitesmgmt)
❌ api/v1/sites/set-default-site/{user_id}/{site_id}/ (sitesmgmt)
```

## 🎯 **Solution Proposée - Architecture Unifiée**

### 🏗️ **Structure Standardisée**

```
/api/v1/users/{user_id}/assignments/
├── GET    /                           → Liste des assignations
├── POST   /                           → Créer une assignation
├── GET    /{assignment_id}/           → Détails d'une assignation
├── PUT    /{assignment_id}/           → Modifier une assignation
├── DELETE /{assignment_id}/           → Supprimer une assignation
├── POST   /{assignment_id}/set-default/ → Définir comme site par défaut
└── POST   /{assignment_id}/activate/    → Activer/désactiver
```

### 📝 **Nomenclature Unifiée**

| Fonctionnalité | Endpoint | Méthode | Description |
|----------------|----------|---------|-------------|
| **Liste** | `/assignments/` | GET | Récupérer toutes les assignations |
| **Création** | `/assignments/` | POST | Créer une nouvelle assignation |
| **Détails** | `/assignments/{id}/` | GET | Récupérer une assignation |
| **Modification** | `/assignments/{id}/` | PUT/PATCH | Modifier une assignation |
| **Suppression** | `/assignments/{id}/` | DELETE | Supprimer une assignation |
| **Site par défaut** | `/assignments/{id}/set-default/` | POST | Définir comme site par défaut |
| **Activation** | `/assignments/{id}/activate/` | POST | Activer/désactiver |

## 🔄 **Plan d'Implémentation**

### **Phase 1 : Nettoyage des Endpoints Redondants**

#### 1.1 **Supprimer les endpoints de `sitesmgmt/urls.py`**
```python
# À SUPPRIMER de sitesmgmt/urls.py
path('assign-user/', views.assign_user_to_site, name='assign-user'),
path('remove-user/<int:user_id>/<int:site_id>/', views.remove_user_from_site, name='remove-user'),
path('set-default-site/<int:user_id>/<int:site_id>/', views.set_default_site, name='set-default-site'),
```

#### 1.2 **Supprimer les vues correspondantes de `sitesmgmt/views.py`**
```python
# À SUPPRIMER de sitesmgmt/views.py
@api_view(['POST'])
def assign_user_to_site(request): ...

@api_view(['DELETE'])
def remove_user_from_site(request, user_id, site_id): ...

@api_view(['POST'])
def set_default_site(request, user_id, site_id): ...
```

### **Phase 2 : Standardisation de `administration/urls.py`**

#### 2.1 **URLs Unifiées**
```python
# administration/urls.py
urlpatterns = [
    # Endpoints unifiés pour les assignations
    path('users/<int:user_id>/assignments/', include([
        path('', UserSiteAssignmentViewSet.as_view({
            'get': 'list',
            'post': 'create'
        }), name='user-assignments'),
        
        path('<int:pk>/', UserSiteAssignmentViewSet.as_view({
            'get': 'retrieve',
            'put': 'update',
            'patch': 'partial_update',
            'delete': 'destroy'
        }), name='user-assignment-detail'),
        
        path('<int:pk>/set-default/', UserSiteAssignmentViewSet.as_view({
            'post': 'set_default'
        }), name='user-assignment-set-default'),
        
        path('<int:pk>/activate/', UserSiteAssignmentViewSet.as_view({
            'post': 'activate'
        }), name='user-assignment-activate'),
    ])),
]
```

### **Phase 3 : Mise à Jour des ViewSets**

#### 3.1 **UserSiteAssignmentViewSet Unifié**
```python
# administration/views.py
class UserSiteAssignmentViewSet(viewsets.ModelViewSet):
    """ViewSet unifié pour la gestion des assignations utilisateur-site"""
    serializer_class = UserSiteAssignmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user_id = self.kwargs.get('user_id')
        return UserSiteAssignment.objects.filter(
            user_id=user_id, 
            is_active=True
        ).select_related('site', 'role', 'user')
    
    @action(detail=True, methods=['post'])
    def set_default(self, request, user_id=None, pk=None):
        """Définir un site comme site par défaut"""
        assignment = self.get_object()
        assignment.set_as_default()
        return Response({'success': True, 'message': 'Site défini comme par défaut'})
    
    @action(detail=True, methods=['post'])
    def activate(self, request, user_id=None, pk=None):
        """Activer/désactiver une assignation"""
        assignment = self.get_object()
        is_active = request.data.get('is_active', True)
        assignment.is_active = is_active
        assignment.save()
        return Response({'success': True, 'message': f'Assignation {"activée" if is_active else "désactivée"}'})
```

### **Phase 4 : Mise à Jour des Sérialiseurs**

#### 4.1 **Sérialiseur Unifié**
```python
# administration/serializers.py
class UserSiteAssignmentSerializer(serializers.ModelSerializer):
    """Sérialiseur unifié pour les assignations utilisateur-site"""
    
    class Meta:
        model = UserSiteAssignment
        fields = [
            'id', 'user', 'site', 'role', 'session_type',
            'starts_at', 'ends_at', 'is_active', 'is_default',
            'created_at', 'updated_at', 'created_by'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate(self, data):
        """Validation unifiée"""
        # Vérifier que l'utilisateur n'a pas déjà accès à ce site
        if UserSiteAssignment.objects.filter(
            user=data['user'],
            site=data['site'],
            is_active=True
        ).exists():
            raise serializers.ValidationError("L'utilisateur a déjà accès à ce site")
        
        # Gérer le site par défaut
        if data.get('is_default', False):
            UserSiteAssignment.objects.filter(
                user=data['user'],
                is_default=True
            ).update(is_default=False)
        
        return data
```

### **Phase 5 : Mise à Jour du Frontend**

#### 5.1 **Service Unifié**
```typescript
// frontend/src/services/userAssignments.ts
class UserAssignmentService {
  // Endpoints unifiés
  private getBaseUrl(userId: string) {
    return `/api/v1/users/${userId}/assignments/`;
  }
  
  async getAssignments(userId: string): Promise<UserSiteAssignment[]> {
    const response = await apiService.get(this.getBaseUrl(userId));
    return response.data;
  }
  
  async createAssignment(userId: string, data: CreateAssignmentRequest): Promise<UserSiteAssignment> {
    const response = await apiService.post(this.getBaseUrl(userId), data);
    return response.data;
  }
  
  async updateAssignment(userId: string, assignmentId: string, data: UpdateAssignmentRequest): Promise<UserSiteAssignment> {
    const response = await apiService.put(`${this.getBaseUrl(userId)}${assignmentId}/`, data);
    return response.data;
  }
  
  async deleteAssignment(userId: string, assignmentId: string): Promise<void> {
    await apiService.delete(`${this.getBaseUrl(userId)}${assignmentId}/`);
  }
  
  async setDefaultSite(userId: string, assignmentId: string): Promise<void> {
    await apiService.post(`${this.getBaseUrl(userId)}${assignmentId}/set-default/`);
  }
  
  async activateAssignment(userId: string, assignmentId: string, isActive: boolean): Promise<void> {
    await apiService.post(`${this.getBaseUrl(userId)}${assignmentId}/activate/`, { is_active: isActive });
  }
}
```

## 📅 **Planning d'Implémentation**

### **Semaine 1 : Nettoyage**
- [ ] Supprimer les endpoints redondants de `sitesmgmt`
- [ ] Supprimer les vues correspondantes
- [ ] Tester que l'application fonctionne toujours

### **Semaine 2 : Standardisation**
- [ ] Mettre à jour `administration/urls.py`
- [ ] Refactoriser `UserSiteAssignmentViewSet`
- [ ] Mettre à jour les sérialiseurs

### **Semaine 3 : Tests et Validation**
- [ ] Tester tous les endpoints unifiés
- [ ] Valider la compatibilité avec le frontend
- [ ] Mettre à jour la documentation

### **Semaine 4 : Frontend et Déploiement**
- [ ] Mettre à jour le service frontend
- [ ] Tester l'interface utilisateur
- [ ] Déployer en production

## 🎯 **Bénéfices de l'Uniformisation**

### ✅ **Avantages Techniques**
- **Réduction de la complexité** : 90 → 15 endpoints
- **Maintenance simplifiée** : Un seul endroit pour les assignations
- **Cohérence des données** : Un seul modèle de données
- **Tests facilités** : Moins d'endpoints à tester

### ✅ **Avantages Utilisateur**
- **Interface unifiée** : Même logique partout
- **Performance améliorée** : Moins de requêtes redondantes
- **Gestion d'erreurs cohérente** : Messages d'erreur uniformes

### ✅ **Avantages Développement**
- **Code plus maintenable** : Architecture claire
- **Nouvelles fonctionnalités** : Facile à ajouter
- **Documentation simplifiée** : Un seul endroit à documenter

## 🚀 **Conclusion**

L'uniformisation des endpoints d'assignation de sites est **essentielle** pour :
- **Simplifier l'architecture** du système
- **Améliorer la maintenabilité** du code
- **Offrir une meilleure expérience utilisateur**
- **Faciliter le développement futur**

Ce plan garantit une **migration progressive** sans impact sur les utilisateurs existants.
