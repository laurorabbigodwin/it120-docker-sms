# SMS Sender – Dockerized Django + PostgreSQL

IT 120 – Integrative Programming and Technologies 2 · Final Project (Docker + Design Pattern)

A Django web application that sends SMS messages (via Twilio or a built-in console provider), stores every message in PostgreSQL, and runs fully in Docker containers using Docker Compose.

**Design pattern:** Strategy (+ a small Factory). See `docs/DOCUMENTATION.md`.

## Features
- Login-protected pages (Django authentication)
- Send an SMS (create) → saved to the database with status, provider, and provider message id
- Message history (read) and delete
- `/health/` endpoint showing that the web container can reach the database container
- Swappable SMS providers through the Strategy pattern (`console` or `twilio`)

## Architecture
```
Web Browser ──► web container (Django + Gunicorn, :8000) ──► db container (PostgreSQL, :5432)
                                                                    │
                                                          named volume: pgdata
```

## Prerequisites
- Docker Engine / Docker Desktop with Docker Compose v2 (`docker --version`, `docker compose version`)
- Git

## Quick start
```bash
git clone <your-repository-url>
cd sms-docker-project

cp .env.example .env          # Windows PowerShell: Copy-Item .env.example .env
# Edit .env: set DJANGO_SECRET_KEY, DJANGO_SUPERUSER_PASSWORD, POSTGRES_PASSWORD

docker compose up --build -d
docker compose ps
```
Open <http://localhost:8000> and log in with `DJANGO_SUPERUSER_USERNAME` / `DJANGO_SUPERUSER_PASSWORD` from your `.env`.

Health check: <http://localhost:8000/health/>

## Using Twilio (real SMS)
In `.env` set:
```
SMS_PROVIDER=twilio
TWILIO_ACCOUNT_SID=ACxxxxxxxx
TWILIO_AUTH_TOKEN=xxxxxxxx
TWILIO_FROM_NUMBER=+1xxxxxxxxxx
```
then `docker compose up -d --force-recreate web`. On a Twilio trial account you can only text numbers you have verified in the Twilio console.

With `SMS_PROVIDER=console` (default) nothing is sent; the message is printed in the logs: `docker compose logs web`.

## Useful Docker commands
| Purpose | Command |
|---|---|
| Versions | `docker --version` · `docker compose version` |
| Build image only | `docker build -t sms-app .` |
| List images | `docker images` |
| Build + run services | `docker compose up --build -d` |
| Running containers | `docker ps` |
| All containers | `docker ps -a` |
| Compose services | `docker compose ps` |
| Logs | `docker logs sms_web` · `docker compose logs` |
| Inspect | `docker inspect sms_web` |
| Stop / start one container | `docker stop sms_web` · `docker start sms_web` |
| Shell inside container | `docker compose exec web sh` |
| Open the database | `docker compose exec db psql -U <POSTGRES_USER> -d <POSTGRES_DB>` |
| Stop + remove containers | `docker compose down` |
| Remove containers AND data | `docker compose down -v` |
| Inspect volume | `docker volume ls` · `docker volume inspect sms-docker-project_pgdata` |

## Proving data persistence (volume)
1. Log in and send a message so it appears in History.
2. `docker compose down` (do **not** add `-v`).
3. `docker compose up -d`
4. Log in again → the message is still there, because it lives in the `pgdata` volume.

## Running tests
```bash
docker compose exec web python manage.py test
```

## Project structure
```
├── Dockerfile
├── docker-compose.yml
├── entrypoint.sh            # migrate → collectstatic → create admin → gunicorn
├── .env.example             # copy to .env (never commit .env)
├── manage.py
├── requirements.txt
├── sms_project/             # Django settings / urls / wsgi
├── sms/
│   ├── models.py            # Message model
│   ├── views.py, forms.py, urls.py
│   ├── services/
│   │   ├── providers.py     # STRATEGY interface + Twilio/Console strategies + factory
│   │   └── sms_service.py   # Strategy context
│   ├── templates/
│   └── tests.py
└── docs/
    ├── DOCUMENTATION.md     # source for the required PDF
    └── DEMO_SCRIPT.md       # video checklist
```

## Troubleshooting
- **Port 8000 already in use:** change `"8000:8000"` to `"8080:8000"` in `docker-compose.yml`, then open `http://localhost:8080` (also add that origin to `DJANGO_CSRF_TRUSTED_ORIGINS`).
- **`DJANGO_SECRET_KEY` error:** make sure `.env` exists and the key is set.
- **Changed `.env` but nothing changed:** run `docker compose up -d --force-recreate`.
- **Start fresh:** `docker compose down -v && docker compose up --build -d`.
