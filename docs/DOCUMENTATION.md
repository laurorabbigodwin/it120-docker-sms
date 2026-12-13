# SMS Sender – Dockerized Application
**IT 120 – Integrative Programming and Technologies 2 · Final Project · 1st Semester 2026-2027**

Group members: Rabbi Godwin Lauro, Jannah Mae Ynion, Myrajem Mapilit
Repository: https://github.com/laurorabbigodwin/it120-docker-sms

> Tip: convert this file to PDF (e.g., paste into Word/Google Docs, or `pandoc DOCUMENTATION.md -o documentation.pdf`) and replace the _(fill in)_ placeholders and screenshot notes.

---

## 1. System Overview
SMS Sender is a web application built with Django. Authenticated users can send SMS messages, view the history of all messages (recipient, text, provider, status, provider message id), and delete records. Every message is stored in a PostgreSQL database. The system runs in two Docker containers managed with Docker Compose.

**Purpose:** demonstrate how Docker packages an application and its supporting service (database) in a consistent, portable, manageable environment, together with a software design pattern (Strategy) implemented in real source code.

**Main features:** login, send SMS, message history, delete record, `/health/` endpoint (app ↔ database check), swappable SMS providers.

## 2. Technologies Used
| Technology | Use |
|---|---|
| Python 3.12 / Django 5.1 | Web framework (MVC/MVT) |
| PostgreSQL 16 | Database |
| Gunicorn | Production WSGI server |
| WhiteNoise | Serving static files |
| Twilio Python SDK | Real SMS delivery |
| Docker, Docker Compose | Containerization and orchestration |
| Git / GitHub | Version control |

## 3. Docker Architecture
```mermaid
flowchart LR
    B[Web Browser] -- "localhost:8000" --> W["web container<br/>Django + Gunicorn :8000"]
    W -- "Compose network, host 'db':5432" --> D["db container<br/>PostgreSQL :5432"]
    D --- V[("named volume<br/>pgdata")]
```
**Docker concepts used:** Docker Engine/daemon/client (CLI), image (`sms-app`, `postgres:16-alpine`), containers (`sms_web`, `sms_db`), registry (Docker Hub for base images).

**Containers vs. virtual machines:** containers share the host OS kernel and package only the app and its dependencies, so they are lighter, start faster, and use fewer resources than VMs, which each run a full guest OS.

## 4. Docker Implementation
### 4.1 Dockerfile
Based on `python:3.12-slim`; installs dependencies first (layer caching), copies the source, runs as a non-root user, exposes port 8000, and starts through `entrypoint.sh` (migrate → collectstatic → create admin → Gunicorn).

### 4.2 Docker Compose (`docker-compose.yml`)
- **db**: `postgres:16-alpine`, configured by environment variables, data in the `pgdata` named volume, healthcheck with `pg_isready`.
- **web**: built from the Dockerfile, port mapping `8000:8000`, `depends_on` the healthy `db` service.

### 4.3 Environment variables
All configuration (secret key, database credentials, SMS provider, Twilio credentials) is read from `.env`, which is excluded by `.gitignore`/`.dockerignore`. Only `.env.example` with placeholder values is committed.

### 4.4 Volumes
The named volume `pgdata` stores `/var/lib/postgresql/data`. Data persists after `docker compose down`; it is removed only with `docker compose down -v`.

### 4.5 Container lifecycle commands
Create/start: `docker compose up --build -d` · List: `docker ps`, `docker ps -a` · Logs: `docker logs sms_web` · Inspect: `docker inspect sms_web` · Stop/Start: `docker stop sms_web` / `docker start sms_web` · Remove: `docker rm -f sms_web`, `docker compose down`.

## 5. Software Design Pattern Implementation

### 5.1 Selected Design Pattern
**Strategy Pattern** (with a small **Factory** function that chooses the strategy).

### 5.2 Purpose
Strategy defines a family of interchangeable algorithms behind one interface so the algorithm can be selected and swapped at runtime without changing the code that uses it.

### 5.3 Reason for Selection
Sending an SMS can be done through different providers (Twilio, a console/mock provider for testing, or others like Semaphore or Vonage). Each provider has a different API, but the application only needs "send this text to this number". Strategy isolates the provider-specific code, avoids `if provider == "twilio"` branching in views, and lets us demo and test without paying for real SMS.

### 5.4 Implementation
- `SMSProvider` (abstract class) – the **Strategy interface** with `send(to, body)`.
- `TwilioProvider`, `ConsoleProvider` – **concrete strategies**.
- `get_provider()` – **factory** that reads `SMS_PROVIDER` and returns the matching strategy.
- `SMSService` – the **context**; holds a provider and calls `provider.send()`, then saves the result in the database.
- `views.send_view` – the client; depends only on `SMSService`.

### 5.5 Code Implementation
`sms/services/providers.py`
```python
class SMSProvider(ABC):
    name = "base"
    @abstractmethod
    def send(self, to: str, body: str) -> str: ...

class TwilioProvider(SMSProvider):
    name = "twilio"
    def send(self, to, body):
        client = Client(self.account_sid, self.auth_token)
        message = client.messages.create(to=to, from_=self.from_number, body=body)
        return message.sid

class ConsoleProvider(SMSProvider):
    name = "console"
    def send(self, to, body):
        logger.info("[CONSOLE SMS] to=%s body=%s", to, body)
        return f"console-{abs(hash((to, body))) % 10**8:08d}"

PROVIDERS = {"twilio": TwilioProvider, "console": ConsoleProvider}

def get_provider() -> SMSProvider:
    name = os.getenv("SMS_PROVIDER", "console").strip().lower()
    return PROVIDERS[name]()
```
`sms/services/sms_service.py`
```python
class SMSService:
    def __init__(self, provider: SMSProvider | None = None):
        self._provider = provider or get_provider()

    def send_message(self, to_number, body):
        message_id = self._provider.send(to_number, body)   # strategy call
        return Message.objects.create(...)                   # persist result
```
`sms/views.py`
```python
service = SMSService()
result = service.send_message(form.cleaned_data["to_number"], form.cleaned_data["body"])
```
Explanation: the view never imports Twilio. Changing `SMS_PROVIDER` in `.env` changes the behavior with no code change. A new provider needs only one new class and one dictionary entry.

### 5.6 Architecture / Diagram
```mermaid
classDiagram
    class SMSProvider {
        <<interface>>
        +name
        +send(to, body) str
    }
    class TwilioProvider { +send(to, body) }
    class ConsoleProvider { +send(to, body) }
    class SMSService {
        -provider: SMSProvider
        +send_message(to, body) Message
    }
    class get_provider { <<factory>> }
    class send_view { <<client>> }
    SMSProvider <|.. TwilioProvider
    SMSProvider <|.. ConsoleProvider
    SMSService o--> SMSProvider
    get_provider ..> SMSProvider : creates
    SMSService ..> get_provider : uses
    send_view --> SMSService
```

### 5.7 Benefits and Limitations
**Benefits:** provider code is isolated (organization); new providers are added without modifying existing code (flexibility, open/closed principle); providers can be reused and tested independently (see `sms/tests.py` – a `FailingProvider` is swapped in to test error handling); view code stays simple (maintainability).
**Limitations:** adds extra classes/files for a small app; the registry dictionary must be updated for each new provider; all providers must fit the same `send(to, body)` interface, so provider-specific features (e.g., delivery receipts, media) need interface changes.

*(The project also follows Django's MVT structure: `models.py`, `views.py`, templates.)*

## 6. Testing Results
Automated tests (`docker compose exec web python manage.py test`) cover: provider factory selection, strategy swap and failure handling, login protection, sending, validation, history/delete, and the health endpoint. **9 tests, all passing.**

Manual tests to screenshot (fill in results):
| # | Test | Expected | Result |
|---|---|---|---|
| 1 | `docker compose up --build -d` | Both services Up/healthy | |
| 2 | Open http://localhost:8000 | Login page shown | |
| 3 | Send SMS (console) | "Sent" record + log line | |
| 4 | Send SMS (twilio, verified number) | SMS received | |
| 5 | `docker compose down` then `up -d` | Records still present (volume) | |
| 6 | `/health/` | `"database": "ok"` | |

## 7. Screenshots (insert)
Image build · `docker images` · `docker compose ps` · `docker ps` · port mapping · `docker volume ls/inspect` · app pages · logs · inspect · stop/start/rm · design-pattern code in the editor.

## 8. Advantages and Limitations of Docker for This Project
**Advantages:** same environment on every machine; one command starts web + database; easy cleanup; configuration via environment variables; data persists with volumes.
**Limitations:** learning curve; extra resource usage (especially Docker Desktop on Windows/macOS); volumes require backup planning; image rebuilds are needed after dependency changes.

## 9. Docker and Modern Development Practices
Docker supports DevOps and CI/CD by giving build and deployment pipelines an identical, versioned artifact (the image). It enables microservices by packaging each service independently with its own dependencies, which Compose (or an orchestrator) can run together.
