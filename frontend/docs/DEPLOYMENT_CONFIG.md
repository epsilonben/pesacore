# 📚 Configuration du Déploiement de Documentation

## Vue d'ensemble

Ce fichier contient la configuration pour le déploiement automatique de la documentation sur différentes plateformes.

## 🚀 Scripts de Déploiement

### Package.json Scripts

```json
{
  "scripts": {
    "docs:generate": "node scripts/generate-docs.js",
    "docs:typedoc": "typedoc",
    "docs:typedoc:serve": "typedoc --serve",
    "docs:typedoc:watch": "typedoc --watch",
    "docs:serve": "npx serve docs -p 3001",
    "docs:validate": "npx markdown-link-check docs/**/*.md",
    "docs:build": "npm run docs:typedoc && npm run docs:generate",
    "docs:deploy": "npm run docs:build && npm run docs:deploy:gh-pages"
  }
}
```

## 🌐 Déploiement GitHub Pages

### Configuration GitHub Actions

```yaml
# .github/workflows/docs.yml
name: Deploy Documentation

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  docs:
    runs-on: ubuntu-latest
    
    steps:
      - name: Checkout
        uses: actions/checkout@v3
        
      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'
          cache: 'npm'
          
      - name: Install dependencies
        run: npm ci
        
      - name: Generate documentation
        run: npm run docs:build
        
      - name: Deploy to GitHub Pages
        uses: peaceiris/actions-gh-pages@v3
        if: github.ref == 'refs/heads/main'
        with:
          github_token: ${{ secrets.GITHUB_TOKEN }}
          publish_dir: ./docs
```

### Configuration GitHub Pages

1. **Aller dans Settings > Pages**
2. **Source** : GitHub Actions
3. **Branch** : gh-pages
4. **Folder** : /docs

## 🔧 Configuration Vercel

### vercel.json

```json
{
  "version": 2,
  "builds": [
    {
      "src": "docs/**/*",
      "use": "@vercel/static"
    }
  ],
  "routes": [
    {
      "src": "/docs/(.*)",
      "dest": "/docs/$1"
    },
    {
      "src": "/",
      "dest": "/docs/index.html"
    }
  ]
}
```

### Déploiement Vercel

```bash
# Installer Vercel CLI
npm install -g vercel

# Déployer
vercel --prod
```

## 🌍 Configuration Netlify

### netlify.toml

```toml
[build]
  publish = "docs"
  command = "npm run docs:build"

[build.environment]
  NODE_VERSION = "18"

[[redirects]]
  from = "/*"
  to = "/index.html"
  status = 200
```

### Déploiement Netlify

```bash
# Installer Netlify CLI
npm install -g netlify-cli

# Déployer
netlify deploy --prod --dir=docs
```

## 📦 Configuration Docker

### Dockerfile

```dockerfile
FROM node:18-alpine as builder

WORKDIR /app
COPY package*.json ./
RUN npm ci

COPY . .
RUN npm run docs:build

FROM nginx:alpine
COPY --from=builder /app/docs /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

### nginx.conf

```nginx
server {
    listen 80;
    server_name localhost;
    
    location / {
        root /usr/share/nginx/html;
        index index.html;
        try_files $uri $uri/ /index.html;
    }
    
    location /docs {
        alias /usr/share/nginx/html;
        try_files $uri $uri/ /index.html;
    }
}
```

## 🔄 Intégration Continue

### GitHub Actions Complet

```yaml
name: CI/CD Documentation

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: '18'
      - run: npm ci
      - run: npm run lint
      - run: npm run type-check
      - run: npm test

  docs:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: '18'
      - run: npm ci
      - run: npm run docs:build
      - uses: actions/upload-artifact@v3
        with:
          name: documentation
          path: docs

  deploy:
    needs: [test, docs]
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v3
      - uses: actions/download-artifact@v3
        with:
          name: documentation
          path: docs
      - uses: peaceiris/actions-gh-pages@v3
        with:
          github_token: ${{ secrets.GITHUB_TOKEN }}
          publish_dir: ./docs
```

## 📊 Monitoring et Analytics

### Google Analytics

```html
<!-- docs/index.html -->
<script async src="https://www.googletagmanager.com/gtag/js?id=GA_MEASUREMENT_ID"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'GA_MEASUREMENT_ID');
</script>
```

### Plausible Analytics

```html
<!-- docs/index.html -->
<script defer data-domain="docs.pontbascule.com" src="https://plausible.io/js/script.js"></script>
```

## 🔒 Sécurité

### Headers de Sécurité

```nginx
# nginx.conf
add_header X-Frame-Options "SAMEORIGIN" always;
add_header X-Content-Type-Options "nosniff" always;
add_header X-XSS-Protection "1; mode=block" always;
add_header Referrer-Policy "strict-origin-when-cross-origin" always;
add_header Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline';" always;
```

### Authentification

```yaml
# .github/workflows/docs.yml
- name: Deploy to GitHub Pages
  uses: peaceiris/actions-gh-pages@v3
  with:
    github_token: ${{ secrets.GITHUB_TOKEN }}
    publish_dir: ./docs
    cname: docs.pontbascule.com
```

## 📈 Performance

### Optimisation des Images

```bash
# Optimiser les images
npm install -g imagemin-cli
imagemin docs/assets/*.png --out-dir=docs/assets/optimized
```

### Compression Gzip

```nginx
# nginx.conf
gzip on;
gzip_vary on;
gzip_min_length 1024;
gzip_types text/plain text/css text/xml text/javascript application/javascript application/xml+rss application/json;
```

## 🔧 Maintenance

### Nettoyage Automatique

```bash
# Script de nettoyage
#!/bin/bash
echo "🧹 Nettoyage de la documentation..."

# Supprimer les anciens builds
rm -rf docs/typedoc
rm -rf docs/generated

# Régénérer la documentation
npm run docs:build

echo "✅ Documentation nettoyée et régénérée"
```

### Mise à Jour des Dépendances

```bash
# Mettre à jour TypeDoc
npm update typedoc

# Vérifier les vulnérabilités
npm audit fix
```

---

*Cette configuration est maintenue à jour avec l'évolution du projet.*
