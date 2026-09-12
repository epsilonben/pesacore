# Guide de Déploiement - Pont Bascule

## 📋 Vue d'ensemble

Ce guide vous accompagne dans le déploiement de l'application Pont Bascule, de l'environnement de développement jusqu'à la production.

## 🚀 Déploiement Test (Recommandé)

### Prérequis
- Docker et Docker Compose installés
- Accès au répertoire du projet

### Étapes

1. **Démarrer les services Docker**
   ```bash
   cd backend
   docker-compose up -d db
   docker-compose up -d web
   ```

2. **Exécuter le script de déploiement test**
   ```bash
   docker-compose exec web python /app/deploy_test.py
   ```

3. **Vérifier l'application**
   - URL: http://localhost:8000
   - Utilisateur: admin
   - Mot de passe: admin123

## 🏭 Déploiement Production

### Prérequis
- Serveur avec Docker et Docker Compose
- Variables d'environnement configurées
- Certificats SSL (optionnel)

### Configuration des variables d'environnement

Créez un fichier `.env` dans le répertoire `backend/` :

```env
# Base de données
DATABASE_URL=postgresql://pont_bascule:pont_bascule@db:5432/pont_bascule

# Sécurité
SECRET_KEY=votre-clé-secrète-très-longue-et-complexe
DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1,votre-domaine.com

# Email (optionnel)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=votre-email@gmail.com
EMAIL_HOST_PASSWORD=votre-mot-de-passe-app

# Redis (optionnel)
REDIS_URL=redis://redis:6379/0
```

### Étapes de déploiement

1. **Préparer l'environnement**
   ```bash
   cd backend
   cp .env.example .env
   # Éditer le fichier .env avec vos valeurs
   ```

2. **Démarrer les services**
   ```bash
   docker-compose up -d
   ```

3. **Exécuter le script de déploiement**
   ```bash
   docker-compose exec web python /app/deploy_production.py
   ```

4. **Créer un superutilisateur**
   ```bash
   docker-compose exec web python manage.py createsuperuser
   ```

## 🔧 Scripts de Maintenance

### Vérification des migrations
```bash
docker-compose exec web python /app/check_migrations.py
```

### Optimisation des migrations
```bash
docker-compose exec web python /app/optimize_migrations.py
```

### Nettoyage complet (ATTENTION: Supprime toutes les données)
```bash
docker-compose exec web python /app/cleanup_migrations.py
```

## 📊 Monitoring et Logs

### Voir les logs
```bash
# Tous les services
docker-compose logs -f

# Service web uniquement
docker-compose logs -f web

# Service base de données
docker-compose logs -f db
```

### Vérifier l'état des conteneurs
```bash
docker-compose ps
```

### Redémarrer un service
```bash
docker-compose restart web
```

## 🛠️ Dépannage

### Problèmes courants

1. **Erreur de connexion à la base de données**
   - Vérifiez que le service `db` est démarré
   - Vérifiez les variables d'environnement
   - Attendez que la base de données soit prête

2. **Erreurs de migrations**
   - Exécutez `check_migrations.py` pour diagnostiquer
   - Utilisez `optimize_migrations.py` pour optimiser
   - En dernier recours, utilisez `cleanup_migrations.py`

3. **Problèmes de permissions**
   - Vérifiez les permissions des volumes Docker
   - Redémarrez les conteneurs

4. **Erreurs de fichiers statiques**
   - Exécutez `collectstatic` manuellement
   - Vérifiez la configuration Nginx

### Commandes de diagnostic

```bash
# Vérifier l'état de la base de données
docker-compose exec db psql -U pont_bascule -d pont_bascule -c "\dt"

# Vérifier les migrations
docker-compose exec web python manage.py showmigrations

# Shell Django
docker-compose exec web python manage.py shell

# Vérifier la configuration
docker-compose exec web python manage.py check
```

## 🔒 Sécurité

### Recommandations de production

1. **Variables d'environnement**
   - Utilisez des clés secrètes fortes
   - Ne commitez jamais le fichier `.env`
   - Utilisez un gestionnaire de secrets

2. **Base de données**
   - Changez les mots de passe par défaut
   - Configurez la sauvegarde automatique
   - Utilisez SSL pour les connexions

3. **Application**
   - Désactivez le mode DEBUG
   - Configurez HTTPS
   - Utilisez un reverse proxy (Nginx)

4. **Serveur**
   - Mettez à jour régulièrement
   - Configurez un firewall
   - Surveillez les logs

## 📈 Performance

### Optimisations recommandées

1. **Base de données**
   - Configurez les index appropriés
   - Utilisez la connexion pooling
   - Surveillez les requêtes lentes

2. **Application**
   - Utilisez le cache Redis
   - Optimisez les requêtes Django
   - Configurez la compression

3. **Serveur**
   - Allouez suffisamment de RAM
   - Utilisez SSD pour la base de données
   - Configurez la surveillance

## 🆘 Support

En cas de problème :

1. Consultez les logs
2. Vérifiez la configuration
3. Testez en environnement de développement
4. Contactez l'équipe de développement

## 📝 Changelog

- **v1.0.0** - Guide initial de déploiement
- **v1.1.0** - Ajout des scripts de maintenance
- **v1.2.0** - Amélioration du monitoring
