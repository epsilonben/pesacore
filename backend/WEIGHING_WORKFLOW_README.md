# Système de Workflow de Pesée Multi-Étapes

## Vue d'ensemble

Ce système implémente un workflow de pesée en 4 étapes pour gérer le processus complet de pesée, depuis la première pesée (poids brut) jusqu'à l'archivage du ticket final. Il inclut la gestion des étapes, la traçabilité des actions, et l'intégration avec l'analyse qualité.

## Modèles de données

### 1. WeighingWorkflow

Le modèle principal qui gère l'ensemble du processus de pesée.

**Champs principaux :**
- `id` : Identifiant unique UUID
- `code` : Code unique de la pesée (généré automatiquement)
- `tenant_id` / `site_id` : Contexte multi-tenant/multi-site
- `type_pesee` : Réception, Expédition, ou Transfert
- `vehicule`, `remorque`, `transporteur`, `chauffeur` : Informations de transport
- `provenance`, `destination`, `magasin`, `numero_lot` : Origine et destination
- `client`, `fournisseur`, `exportateur` : Parties prenantes
- `produit` : Produit pesé
- `gross_weight`, `tare_weight`, `net_weight` : Poids (brut, tare, net)
- `current_step` : Étape actuelle (1-4)
- `workflow_status` : Statut du workflow
- `observations` : Observations générales

**Statuts de workflow :**
- `DRAFT` : Brouillon
- `GROSS_WEIGHT_SAVED` : Poids brut enregistré
- `QUALITY_ANALYSIS_SAVED` : Analyse qualité enregistrée
- `TARE_WEIGHT_SAVED` : Poids tare enregistré
- `COMPLETED` : Terminé
- `ARCHIVED` : Archivé
- `CANCELLED` : Annulé

### 2. WeighingAnalysis

Gère l'analyse qualité des produits pesés.

**Champs principaux :**
- `workflow` : Référence au workflow parent
- `nb_sacs_declares`, `nb_sacs_sains`, `nb_sacs_recond`, `nb_sacs_humides`, `nb_sacs_dechires` : Comptage des sacs
- `observations` : Observations sur la qualité
- `quality_parameters` : Paramètres qualité au format JSON
- `quality_score` : Score de qualité calculé (0-100%)
- `quality_status` : Statut de qualité (Excellent, Bon, Moyen, Mauvais, Rejeté)

### 3. WeighingStep

Trace chaque étape du workflow avec son statut et ses données.

**Champs principaux :**
- `workflow` : Référence au workflow parent
- `step_number` : Numéro de l'étape (1-4)
- `step_name` : Nom de l'étape
- `status` : Statut de l'étape (PENDING, IN_PROGRESS, COMPLETED, ERROR)
- `step_data` : Données spécifiques à l'étape au format JSON
- `is_validated` : Si l'étape a été validée
- `validation_errors` : Erreurs de validation
- `started_at`, `completed_at` : Timestamps de début et fin
- `user` : Utilisateur qui a effectué l'étape

## Workflow des étapes

### Étape 1 : Pesée brut
- **Objectif** : Saisir les informations générales et capturer le poids brut
- **Validation** : Véhicule, produit, poids brut obligatoires
- **Transition** : Passe automatiquement à l'étape 2 après sauvegarde
- **Statut** : `GROSS_WEIGHT_SAVED`

### Étape 2 : Analyse qualité
- **Objectif** : Saisir les paramètres de qualité et analyser les sacs
- **Validation** : Nombre de sacs déclarés obligatoire
- **Calculs** : Score de qualité automatique basé sur les sacs
- **Transition** : Passe à l'étape 3 après sauvegarde
- **Statut** : `QUALITY_ANALYSIS_SAVED`

### Étape 3 : Pesée tare
- **Objectif** : Capturer le poids tare et calculer le poids net
- **Validation** : Poids tare < poids brut
- **Calculs** : Poids net = poids brut - poids tare
- **Transition** : Passe à l'étape 4 après sauvegarde
- **Statut** : `TARE_WEIGHT_SAVED`

### Étape 4 : Ticket final
- **Objectif** : Afficher le ticket et permettre l'archivage
- **Actions** : Impression, export PDF, envoi email, archivage
- **Statut** : `COMPLETED` ou `ARCHIVED`

## API Endpoints

### Workflows
- `GET /api/weighing/workflows/` : Lister tous les workflows
- `POST /api/weighing/workflows/` : Créer un nouveau workflow
- `GET /api/weighing/workflows/{id}/` : Détails d'un workflow
- `PUT /api/weighing/workflows/{id}/` : Mettre à jour un workflow
- `DELETE /api/weighing/workflows/{id}/` : Supprimer un workflow

### Actions spécifiques
- `POST /api/weighing/workflows/{id}/save-gross-weight/` : Sauvegarder le poids brut
- `POST /api/weighing/workflows/{id}/save-quality-analysis/` : Sauvegarder l'analyse qualité
- `POST /api/weighing/workflows/{id}/save-tare-weight/` : Sauvegarder le poids tare
- `POST /api/weighing/workflows/{id}/complete/` : Marquer comme terminé
- `POST /api/weighing/workflows/{id}/archive/` : Archiver le workflow
- `GET /api/weighing/workflows/{id}/steps/` : Obtenir les étapes
- `POST /api/weighing/workflows/{id}/go-to-step/` : Aller à une étape spécifique

### Listes spécialisées
- `GET /api/weighing/workflows/pending/` : Pesées en attente
- `GET /api/weighing/workflows/completed/` : Pesées terminées

### Analyses qualité
- `GET /api/weighing/analyses/` : Lister les analyses
- `POST /api/weighing/analyses/` : Créer une analyse
- `GET /api/weighing/analyses/{id}/` : Détails d'une analyse

### Étapes
- `GET /api/weighing/steps/` : Lister les étapes
- `POST /api/weighing/steps/` : Créer une étape
- `GET /api/weighing/steps/{id}/` : Détails d'une étape

## Sérialiseurs

### WeighingWorkflowSerializer
Sérialiseur principal avec tous les champs et calculs automatiques.

### WeighingWorkflowCreateSerializer
Pour la création, génère automatiquement le code unique et initialise le statut.

### WeighingWorkflowUpdateSerializer
Pour les mises à jour, permet de modifier les informations générales.

### WeighingWorkflowListSerializer
Version allégée pour les listes avec pagination.

### Sérialiseurs d'actions
- `GrossWeightSaveSerializer` : Validation du poids brut
- `QualityAnalysisSaveSerializer` : Validation de l'analyse qualité
- `TareWeightSaveSerializer` : Validation du poids tare
- `WorkflowArchiveSerializer` : Validation de l'archivage

## Validation et transitions

### Règles de transition
- **Étape 1 → 2** : Poids brut obligatoire
- **Étape 2 → 3** : Analyse qualité obligatoire
- **Étape 3 → 4** : Poids tare obligatoire et < poids brut
- **Étape 4** : Archivage optionnel

### Validation des étapes
- Chaque étape vérifie que les précédentes sont complétées
- Les données sont validées avant sauvegarde
- Les erreurs sont tracées dans `WeighingStep.validation_errors`

### Calculs automatiques
- **Poids net** : Calculé automatiquement si brut et tare disponibles
- **Score qualité** : Basé sur le ratio sacs acceptables / total
- **Statut qualité** : Déterminé automatiquement selon le score

## Traçabilité et audit

### Utilisateurs
- Chaque étape enregistre l'utilisateur qui l'a effectuée
- Traçabilité complète des actions par utilisateur

### Timestamps
- `created_at`, `updated_at` : Création et modification
- `gross_weight_at`, `quality_analysis_at`, `tare_weight_at` : Actions spécifiques
- `archived_at` : Archivage

### Historique des étapes
- Chaque étape conserve ses données et son statut
- Possibilité de revenir aux étapes précédentes
- Validation des transitions entre étapes

## Utilisation

### Création d'un workflow
```python
from weighing.serializers import WeighingWorkflowCreateSerializer

data = {
    'tenant_id': 'uuid-tenant',
    'site_id': 'uuid-site',
    'type_pesee': 'reception',
    'vehicule': 'AB-123-CD',
    'produit': 'Cacao'
}

serializer = WeighingWorkflowCreateSerializer(data=data)
if serializer.is_valid():
    workflow = serializer.save()
    print(f"Workflow créé: {workflow.code}")
```

### Sauvegarde du poids brut
```python
from weighing.serializers import GrossWeightSaveSerializer

data = {'weight': 25000.50, 'observations': 'Pesée stable'}
serializer = GrossWeightSaveSerializer(data=data)
if serializer.is_valid():
    # Utiliser l'action du ViewSet
    response = workflow_viewset.save_gross_weight(request, workflow.id)
```

### Vérification des transitions
```python
workflow = WeighingWorkflow.objects.get(id=workflow_id)

# Vérifier si on peut passer à l'étape suivante
if workflow.can_proceed_to_step(workflow.current_step + 1):
    print("Transition autorisée")
else:
    print("Transition non autorisée")

# Obtenir le statut d'une étape
status = workflow.get_step_status(2)
print(f"Statut étape 2: {status}")
```

## Tests

Le fichier `test_weighing_workflow.py` contient des tests complets pour :
- Création et gestion des workflows
- Transitions entre étapes
- Calculs de qualité
- Sérialisation et validation
- Archivage

Pour exécuter les tests :
```bash
cd backend
python test_weighing_workflow.py
```

## Administration Django

Les modèles sont configurés dans l'admin Django avec :
- Filtres et recherche avancés
- Affichage organisé en sections
- Optimisation des requêtes avec `select_related`
- Gestion des champs en lecture seule

## Évolutions futures

- Intégration avec le système de notifications
- Génération automatique de tickets PDF
- Envoi automatique d'emails
- Intégration avec le système de balance (WebSocket)
- Gestion des rôles et permissions par étape
- Workflows personnalisables par tenant
- Historique des modifications avec versioning
