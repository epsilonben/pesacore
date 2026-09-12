# 📊 Rapport de Dump de la Base de Données

**Date du dump :** 12 septembre 2025, 00:57  
**Fichier :** `pont_bascule_dump_20250912_005752.sql`  
**Taille :** 1.6 MB  
**Base de données :** pont_bascule  
**Utilisateur :** pont_bascule  

## 📋 Résumé des Données

### 🗂️ **Tables Principales (avec données)**

| Table | Inserts | Updates | Deletes | Description |
|-------|---------|---------|---------|-------------|
| `weighing_rolepermission` | 238 | 0 | 142 | Permissions des rôles |
| `weighing_permission` | 92 | 0 | 46 | Permissions système |
| `django_session` | 46 | 46 | 0 | Sessions Django |
| `user_sessions` | 33 | 189 | 0 | Sessions utilisateurs |
| `auth_permission` | 20 | 0 | 0 | Permissions Django |
| `weighing_role` | 18 | 0 | 9 | Rôles système |
| `token_blacklist_outstandingtoken` | 13 | 0 | 0 | Tokens JWT |
| `authentication_loginattempt` | 13 | 0 | 0 | Tentatives de connexion |
| `weighing_userrole` | 3 | 0 | 1 | Rôles utilisateurs |
| `weighing_permissionlog` | 2 | 0 | 0 | Logs de permissions |
| `accounts_user` | 1 | 13 | 0 | Utilisateurs |
| `audit_logs` | 1 | 0 | 4 | Logs d'audit |

### 📊 **Statistiques Globales**

- **Total des tables :** 60
- **Tables avec données :** 12
- **Tables vides :** 48
- **Total des enregistrements :** ~500+

### 🔐 **Système de Permissions**

Le système de permissions est bien configuré avec :
- **92 permissions** définies
- **18 rôles** créés
- **238 assignations** de permissions aux rôles
- **3 utilisateurs** avec des rôles assignés

### 👥 **Utilisateurs et Sessions**

- **1 utilisateur** principal (admin)
- **46 sessions Django** actives
- **33 sessions utilisateurs** personnalisées
- **13 tentatives de connexion** enregistrées

### 🏢 **Données Métier**

Les tables métier sont principalement vides, indiquant un système en phase de configuration :
- **Pesées :** 0 enregistrements
- **Camions :** 0 enregistrements
- **Remorques :** 0 enregistrements
- **Clients :** 0 enregistrements
- **Produits :** 0 enregistrements

## 🚀 **Utilisation du Dump**

### **Restauration (Linux/Mac)**
```bash
./restore_database.sh [nom_du_fichier.sql]
```

### **Restauration (Windows PowerShell)**
```powershell
.\restore_database.ps1 [nom_du_fichier.sql]
```

### **Restauration manuelle**
```bash
# Copier le fichier dans le conteneur
docker cp pont_bascule_dump_20250912_005752.sql backend-db-1:/tmp/

# Restaurer
docker exec -i backend-db-1 psql -U pont_bascule -d pont_bascule < /tmp/pont_bascule_dump_20250912_005752.sql
```

## ⚠️ **Points d'Attention**

1. **Système de permissions complet** : Le système RBAC est entièrement configuré
2. **Données de test limitées** : Peu de données métier, principalement de la configuration
3. **Sessions actives** : Plusieurs sessions en cours, à considérer lors de la restauration
4. **Logs d'audit** : Présence de logs d'audit qui peuvent être utiles pour le debugging

## 🔧 **Maintenance**

### **Nettoyage avant restauration**
```sql
-- Vider les sessions (optionnel)
DELETE FROM django_session;
DELETE FROM user_sessions;

-- Réinitialiser les séquences
SELECT setval('accounts_user_id_seq', 1, false);
```

### **Vérification post-restauration**
```sql
-- Vérifier les utilisateurs
SELECT id, username, email, is_active FROM accounts_user;

-- Vérifier les rôles
SELECT id, name, display_name FROM weighing_role;

-- Vérifier les permissions
SELECT COUNT(*) FROM weighing_permission;
```

## 📁 **Fichiers Associés**

- `pont_bascule_dump_20250912_005752.sql` - Dump complet
- `restore_database.sh` - Script de restauration (Linux/Mac)
- `restore_database.ps1` - Script de restauration (Windows)
- `DATABASE_DUMP_REPORT.md` - Ce rapport

---

**✅ Le dump est prêt pour la sauvegarde et la restauration !**
