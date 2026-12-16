# Déploiement PESACORE (production)

Audit multi-tenant et matrice des permissions : [AUDIT_MULTITENANT.md](AUDIT_MULTITENANT.md), [PERMISSIONS_MATRIX.md](PERMISSIONS_MATRIX.md).

## Domaines

| Domaine | Service |
|---------|---------|
| `pesacore.ci` / `www.pesacore.ci` | Site public (`website`) |
| `app.pesacore.ci` | Application métier (`frontend`) |
| `api.pesacore.ci` | API Django (`backend`) |

## Prérequis serveur

- Docker + Docker Compose v2
- DNS A/AAAA pointant vers le serveur
- TLS : Cloudflare / Caddy / certbot **devant** le proxy (compose expose `:80`)

## Première installation

```bash
git clone <repo> /opt/pesacore
cd /opt/pesacore
cp .env.production.example .env.production
# Éditer .env.production (SECRET_KEY, POSTGRES_PASSWORD, SMTP, …)

docker compose -f docker-compose.prod.yml --env-file .env.production up -d --build
```

Healthchecks :

```bash
curl -fsS http://127.0.0.1/health          # via Host header tests below
curl -fsS -H 'Host: pesacore.ci' http://127.0.0.1/health
curl -fsS -H 'Host: app.pesacore.ci' http://127.0.0.1/health
curl -fsS -H 'Host: api.pesacore.ci' http://127.0.0.1/health/
```

## CI/CD GitHub Actions

Workflows :

- `.github/workflows/ci.yml` — lint/build sur PR et push (path filters)
- `.github/workflows/deploy-production.yml` — build images GHCR + deploy SSH sur `main`

Secrets GitHub requis (Environment `production`) :

| Secret | Usage |
|--------|--------|
| `PRODUCTION_HOST` | IP / hostname SSH |
| `PRODUCTION_USER` | user SSH |
| `PRODUCTION_SSH_KEY` | clé privée |
| `PRODUCTION_PATH` | chemin app (ex. `/opt/pesacore`) |
| `VITE_SITE_URL` | `https://pesacore.ci` |
| `VITE_APP_URL` | `https://app.pesacore.ci` |
| `VITE_API_URL` | `https://api.pesacore.ci/api/v1` |
| `VITE_API_BASE_URL` | `https://api.pesacore.ci/api/v1` |
| `VITE_WS_URL` | `wss://api.pesacore.ci/ws` |

Le token `GITHUB_TOKEN` suffit pour pousser vers `ghcr.io` si le repo a les permissions `packages: write`.

## Ordre de déploiement

1. API (migrations via entrypoint)
2. App
3. Website
4. Proxy

## Mise à jour manuelle

```bash
cd /opt/pesacore
git pull
docker compose -f docker-compose.prod.yml --env-file .env.production pull
docker compose -f docker-compose.prod.yml --env-file .env.production up -d
docker image prune -f
```
