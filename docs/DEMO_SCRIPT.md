# Demo Video Checklist (YouTube – Public or Unlisted)

Split the parts among members so everyone speaks. Suggested length: 8–12 min.

## A. System & Design Pattern (Rubric items 1–7)
1. Introduce the system: SMS sender, login, send, history, delete, health page.
2. Name the pattern: **Strategy** (with a small Factory).
3. Purpose + why it fits: providers can change (Twilio, console, future Semaphore/Vonage) without touching views.
4. Show the diagram (docs/DOCUMENTATION.md → Section 5.6).
5. Open `sms/services/providers.py` – show `SMSProvider`, `TwilioProvider`, `ConsoleProvider`, `get_provider()`.
6. Open `sms/services/sms_service.py` and `sms/views.py` – show the view only calls `SMSService`.
7. Live demo: send a message with `SMS_PROVIDER=console` → show it in `docker compose logs web`.
   Change `.env` to `twilio`, run `docker compose up -d --force-recreate web`, send again → real SMS arrives (use a verified number).
8. Explain benefits (open/closed principle, testability) and limits (more classes, factory must be updated).

## B. Docker (Rubric items 8–17)
9. Explain containerization vs VMs and why Docker is used here.
10. Show and explain the `Dockerfile` and `docker-compose.yml`.
11. `docker --version` and `docker compose version`
12. `docker build -t sms-app .` then `docker images`
13. `docker compose up --build -d` then `docker compose ps`
14. `docker ps`, `docker ps -a`
15. Port mapping: show `8000:8000`, open http://localhost:8000
16. Volumes: `docker volume ls`, `docker volume inspect sms-docker-project_pgdata`; send a message → `docker compose down` → `docker compose up -d` → message still there.
17. Lifecycle: `docker logs sms_web`, `docker inspect sms_web`, `docker stop sms_web`, `docker start sms_web`, `docker rm -f sms_web` (then `docker compose up -d` to recreate).
18. App ↔ DB: open /health/ (`"database": "ok"`), then `docker compose exec db psql -U <user> -d <db> -c "SELECT * FROM sms_message;"`
19. Env vars: show `.env.example` and that `.env` is git-ignored.
20. Advantages (portable, consistent, easy setup) and limitations (learning curve, resource use, data volume management).
