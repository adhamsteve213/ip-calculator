# Network Monitoring & Diagnostics Backend

Production-ready backend built with Django, Django REST Framework, PostgreSQL, Celery, and Redis.

## Features

- JWT authentication with register/login endpoints
- Network diagnostic APIs:
  - `POST /api/ping`
  - `POST /api/traceroute`
  - `POST /api/dns-lookup`
  - `POST /api/port-scan`
  - `POST /api/ip-calculator`
- Monitoring APIs:
  - `POST /api/targets/`
  - `GET /api/targets/`
  - `GET /api/logs/`
- Background checks every 30 seconds via Celery Beat
- Down-target alert logging (prepared for email integration)
- Environment-driven settings with dev/prod split
- Dockerized stack (`web`, `db`, `redis`, `celery`, `celery-beat`)
- Browser UI tool: `GET /tools/ip-calculator/` (vanilla JS)

## Project Structure

```text
apps/
  accounts/
  diagnostics/
  monitoring/
config/
  settings/
    base.py
    dev.py
    prod.py
```

## API Auth Flow

1. Register: `POST /api/auth/register/`
2. Login: `POST /api/auth/login/` (returns access/refresh)
3. Refresh: `POST /api/auth/token/refresh/`
4. Use `Authorization: Bearer <access_token>` for protected endpoints

## Local Development (without Docker)

1. Create `.env` from `.env.example` and set `DJANGO_ENV=dev`.
2. For quick local boot, keep `USE_SQLITE=True` in dev.

```bash
python -m venv .venv
. .venv/Scripts/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Docker Run

```bash
cp .env.example .env
# adjust SECRET_KEY and any host/cors values

docker compose up --build
```

## Diagnostics API Examples

```bash
curl -X POST http://localhost:8000/api/ping \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"host":"google.com"}'

curl -X POST http://localhost:8000/api/port-scan \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"host":"scanme.nmap.org","start_port":20,"end_port":100}'
```

## Monitoring Notes

- Each check creates a `MonitoringLog` row with uptime status and response time.
- If a target is down, `alert_message` is recorded and warning logs are emitted.
- Extend `apps.monitoring.tasks.check_monitored_targets` to send emails/Slack alerts.

