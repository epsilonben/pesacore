# Génération de Données de Test pour le Système de Pesée

## 🎯 Vue d'ensemble

Ce package contient des scripts pour générer des données de test réalistes pour le système de pesée, permettant de tester les fonctionnalités de statistiques, rapports et tableaux de bord.

## 📁 Fichiers inclus

- `generate_test_data.py` - Script principal de génération (standalone)
- `run_generate_data.py` - Script d'exécution simplifié
- `test_data_generation.py` - Script de test et vérification
- `src/weighing/management/commands/generate_test_data.py` - Commande Django
- `DATA_GENERATION_README.md` - Cette documentation

## 🚀 Utilisation

### Méthode 1: Commande Django (Recommandée)

```bash
# Se placer dans le répertoire backend
cd backend

# Générer 120 pesées (défaut)
python manage.py generate_test_data

# Générer un nombre spécifique de pesées
python manage.py generate_test_data --count 200

# Supprimer les pesées existantes avant de générer
python manage.py generate_test_data --clear --count 150
```

### Méthode 2: Script standalone

```bash
# Se placer dans le répertoire backend
cd backend

# Exécuter le script principal
python generate_test_data.py

# Ou utiliser le script d'exécution
python run_generate_data.py --count 200 --clear
```

### Méthode 3: Test des données

```bash
# Vérifier que les données ont été générées correctement
python test_data_generation.py
```

## 📊 Données générées

### Entités créées

#### **Produits (10 types)**
- Produit Premium, Coton Bio, Karité Pur, Arachide Grillée
- Café Arabica, Cacao Fino, Blé Tendre, Maïs Jaune
- Orge Maltée, Soja Bio

#### **Acteurs (8 de chaque type)**
- **Chauffeurs** : Moussa Traoré, Fatoumata Diallo, etc.
- **Clients** : Coopérative Agro Mali, Export Coton SA, etc.
- **Fournisseurs** : Ferme Agricole, Cotonniers Unis, etc.
- **Transporteurs** : Transport Mali Express, Logistique Plus, etc.
- **Exportateurs** : Export Mali SA, International Trade, etc.

#### **Véhicules (8 véhicules + 8 remorques)**
- Mercedes Actros, Volvo FH16, Scania R500, MAN TGX
- Iveco Stralis, Renault T480, DAF XF, Mercedes Arocs
- Remorques Krone, Schmitz, Kögel

### Pesées générées

#### **Caractéristiques**
- **Nombre** : 120 par défaut (configurable)
- **Période** : 6 derniers mois avec dates aléatoires
- **Poids** : 15 000 - 25 000 kg (brut), 8 000 - 12 000 kg (tare)
- **Heures** : 6h-18h (entrée), 1-4h après (sortie)

#### **Répartition des statuts**
- **60%** Complétées (COMPLETEE)
- **15%** Refoulées (REFOULEE)
- **10%** En cours (EN_COURS)
- **8%** Tare enregistrée (TARE_ENREGISTREE)
- **5%** Brut enregistré (BRUT_ENREGISTRE)
- **2%** En attente tare (EN_ATTENTE_TARE)

#### **Types de pesée**
- **Réception** (33%)
- **Expédition** (33%)
- **Transfert** (33%)

#### **Données géographiques**
- **Provenances** : Bamako, Sikasso, Koutiala, Ségou, etc.
- **Destinations** : Ports de Dakar, Abidjan, Lomé, Cotonou, etc.

## 🔧 Configuration avancée

### Personnaliser les données

Pour modifier les données générées, éditez les listes dans `generate_test_data.py` :

```python
# Ajouter de nouveaux produits
PRODUITS_DATA.append({
    'nom': 'Nouveau Produit',
    'type': TypeProduit.ANACARDE,
    'categorie': 'Nouvelle Catégorie',
    'poids_moyen': 30.0
})

# Modifier la répartition des statuts
statut_weights = {
    StatutPesee.COMPLETEE: 0.7,  # 70% complétées
    StatutPesee.REFOULEE: 0.1,   # 10% refoulées
    # ...
}
```

### Ajuster les poids

```python
# Modifier la plage des poids
poids_brut = Decimal(str(random.uniform(10000, 30000)))  # 10-30 tonnes
poids_tare = Decimal(str(random.uniform(5000, 15000)))   # 5-15 tonnes
```

## 📈 Vérification des données

### Script de test

Le script `test_data_generation.py` vérifie :

- ✅ Nombre total de pesées
- ✅ Répartition par statut
- ✅ Répartition par type de produit
- ✅ Intégrité des relations
- ✅ Cohérence des poids
- ✅ Distribution des dates

### Exemple de sortie

```
=== TEST DE LA GÉNÉRATION DE DONNÉES ===

📊 Total des pesées: 120

📈 Répartition par statut:
  Complétée: 72 (60.0%)
  Refoulée: 18 (15.0%)
  En cours: 12 (10.0%)
  Tare enregistrée: 10 (8.3%)
  Brut enregistré: 6 (5.0%)
  En attente de tare: 2 (1.7%)

🌾 Répartition par type de produit:
  Anacarde: 12 (10.0%)
  Coton: 12 (10.0%)
  Karité: 12 (10.0%)
  Arachide: 12 (10.0%)
  Café: 12 (10.0%)
  Cacao: 12 (10.0%)
  Blé tendre: 12 (10.0%)
  Maïs: 12 (10.0%)
  Orge: 12 (10.0%)
  Soja: 12 (10.0%)

🔗 Vérification des relations:
  Produits: 10
  Chauffeurs: 8
  Clients: 8
  Fournisseurs: 8
  Transporteurs: 8
  Exportateurs: 8
  Véhicules: 8
  Remorques: 8

✅ Test terminé avec succès!
```

## 🐛 Dépannage

### Erreurs courantes

#### **"No module named 'django'"**
```bash
# Activer l'environnement virtuel
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows

# Installer les dépendances
pip install -r requirements.txt
```

#### **"Database connection error"**
```bash
# Démarrer les services Docker
docker-compose up -d

# Vérifier le statut
docker-compose ps
```

#### **"Permission denied"**
```bash
# Rendre le script exécutable
chmod +x generate_test_data.py
chmod +x run_generate_data.py
chmod +x test_data_generation.py
```

### Nettoyage des données

```bash
# Supprimer toutes les pesées
python manage.py shell
>>> from weighing.models import Pesee
>>> Pesee.objects.all().delete()

# Ou utiliser l'option --clear
python manage.py generate_test_data --clear
```

## 📊 Utilisation avec les statistiques

Une fois les données générées, vous pouvez :

1. **Accéder à la page de statistiques** dans l'interface web
2. **Voir les graphiques** avec des données réalistes
3. **Tester les rapports** prédéfinis et personnalisés
4. **Exporter les données** en PDF/Excel/CSV

### Exemples de visualisations

- **Graphiques temporels** : Évolution sur 6 mois
- **Répartition par statut** : Diagrammes en secteurs
- **Analyse par produit** : Graphiques en barres
- **Performance des acteurs** : Tableaux de bord

## 🔄 Mise à jour des données

### Ajouter de nouvelles pesées

```bash
# Générer 50 pesées supplémentaires
python manage.py generate_test_data --count 50
```

### Régénérer complètement

```bash
# Supprimer et recréer toutes les données
python manage.py generate_test_data --clear --count 200
```

## 📝 Notes importantes

- Les données sont générées avec des **références uniques**
- Les **relations** sont correctement liées aux entités existantes
- Les **dates** sont réparties sur 6 mois pour des statistiques réalistes
- Les **poids** respectent les contraintes métier
- Les **statuts** suivent une distribution réaliste

## 🎯 Prochaines étapes

1. **Générer les données** : `python manage.py generate_test_data`
2. **Vérifier les données** : `python test_data_generation.py`
3. **Accéder à l'interface** : Ouvrir la page de statistiques
4. **Explorer les fonctionnalités** : Graphiques, rapports, exports

Les données de test permettront de démontrer pleinement les capacités du système de statistiques et de rapports !
