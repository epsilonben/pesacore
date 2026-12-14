# PESACORE — Site public

Application vitrine séparée (Vite + React + Tailwind), branchée sur l’API Django existante.

## Démarrage

```bash
cd website
npm install
npm run dev
```

Ouvre [http://localhost:5174](http://localhost:5174).

## Variables d’environnement

| Variable | Description | Défaut |
|----------|-------------|--------|
| `VITE_API_URL` | Base API (vide = proxy Vite `/api` → backend) | `` |
| `VITE_APP_URL` | URL de l’application métier (bouton Connexion) | `http://localhost:3000` |
| `VITE_SITE_URL` | URL canonique du site (SEO / OG) | `http://localhost:5174` |

## API utilisées

- `POST /api/v1/public/access-requests/` — demande d’accès / présentation
- `POST /api/v1/public/contact/` — contact
- `GET/PATCH /api/v1/public/admin/access-requests/` — consultation staff (auth plateforme)

Côté backend (`backend/.env`), configurer SMTP et les destinataires des formulaires :

| Variable | Rôle | Exemple |
|----------|------|---------|
| `SMTP_HOST` / `SMTP_PORT` / `SMTP_USER` / `SMTP_PASSWORD` | Relais Brevo | `smtp-relay.brevo.com` |
| `MAIL_FROM_ADDRESS` | Expéditeur | `no-reply@pesacore.ci` |
| `PUBLIC_SITE_NOTIFY_EMAILS` | Destinataire(s) | `contact@pesacore.ci` |
| `PUBLIC_SITE_CC_EMAILS` | Copie(s) | `commercial@pesacore.ci` |

Avant la mise en production, mettre à jour le domaine dans `public/sitemap.xml`, `public/robots.txt` et `VITE_SITE_URL`.
