# Dump de la Structure de Base de Données

## 📋 **Fichier généré :**
- **Nom** : `database_schema.dump`
- **Taille** : 388 KB
- **Type** : PostgreSQL schema dump (structure uniquement)
- **Date** : 12/10/2025 22:09

## 🎯 **Objectif :**
Ce dump contient uniquement la structure de la base de données (tables, colonnes, contraintes, index) sans les données. Il permet de :
- Créer les tables manquantes en production
- Ajouter les colonnes manquantes
- Synchroniser la structure sans affecter les données existantes

## 🔧 **Comment utiliser ce dump :**

### **1. Pour créer une nouvelle base de données :**
```bash
# Créer la base de données
createdb -U pont_bascule pont_bascule_new

# Appliquer le schéma
psql -U pont_bascule -d pont_bascule_new < database_schema.dump
```

### **2. Pour synchroniser une base existante :**
```bash
# Appliquer seulement les éléments manquants
psql -U pont_bascule -d pont_bascule_existing < database_schema.dump
```

### **3. Avec Docker :**
```bash
# Copier le dump dans le conteneur
docker cp database_schema.dump backend-db-1:/tmp/

# Appliquer le schéma
docker exec -i backend-db-1 psql -U pont_bascule -d pont_bascule < /tmp/database_schema.dump
```

## 📊 **Contenu du dump :**

### **Tables incluses :**
- `roles` - Rôles utilisateurs
- `accounts_user` - Utilisateurs
- `accounts_user_groups` - Groupes d'utilisateurs
- `administration_usersession` - Sessions utilisateurs
- `audit_logs` - Logs d'audit
- `auth_group` - Groupes d'authentification
- `auth_permission` - Permissions
- Et toutes les autres tables du système...

### **Éléments inclus :**
- ✅ **Tables** : Structure complète
- ✅ **Colonnes** : Types et contraintes
- ✅ **Index** : Index de performance
- ✅ **Contraintes** : Clés étrangères, uniques, etc.
- ✅ **Séquences** : Auto-increment
- ❌ **Données** : Aucune donnée (schéma uniquement)

## ⚠️ **Précautions :**

### **Avant d'appliquer :**
1. **Sauvegarder** la base de données existante
2. **Tester** sur un environnement de développement
3. **Vérifier** les conflits potentiels

### **Commandes de vérification :**
```bash
# Vérifier les tables existantes
psql -U pont_bascule -d pont_bascule -c "\dt"

# Vérifier la structure d'une table
psql -U pont_bascule -d pont_bascule -c "\d table_name"
```

## 🚀 **Utilisation recommandée :**

1. **Développement** : Appliquer sur une base de test
2. **Staging** : Tester la migration
3. **Production** : Appliquer avec précaution

**Ce dump permet de synchroniser la structure sans perdre les données existantes !** 🎯
