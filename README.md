# DocManager API

REST API for document management with JWT authentication, granular permissions and version history.

Built with **Django REST Framework** and **PostgreSQL**.

---

## Features

- **JWT Authentication** — register, login, token refresh and logout with blacklist
- **Document CRUD** — upload, list, update and delete documents
- **Categories** — organize documents into custom categories
- **Version history** — every upload creates a new version; full history preserved
- **Granular permissions** — share documents with `read`, `write` or `admin` access per user
- **Public documents** — optionally expose documents without authentication
- **S3 support** — switch from local storage to AWS S3 via environment variable
- **Swagger / Redoc** — auto-generated API docs at `/api/docs/` and `/api/redoc/`
- **Pytest** — full test suite with coverage report
- **Docker** — ready to run with `docker compose up`
- **GitHub Actions CI** — runs tests on every push

---

## Tech Stack

- Python 3.11
- Django 4.2 LTS
- Django REST Framework
- SimpleJWT
- drf-spectacular (OpenAPI 3)
- PostgreSQL
- django-storages + boto3 (S3)
- pytest-django
- Docker / docker-compose

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register/` | Register new user |
| POST | `/api/auth/login/` | Login — returns access + refresh tokens |
| POST | `/api/auth/token/refresh/` | Refresh access token |
| POST | `/api/auth/logout/` | Blacklist refresh token |
| GET/PATCH | `/api/auth/me/` | Get or update current user |
| GET/POST | `/api/categories/` | List or create categories |
| GET/PUT/DELETE | `/api/categories/<id>/` | Manage a category |
| GET/POST | `/api/documents/` | List or upload document |
| GET/PUT/DELETE | `/api/documents/<id>/` | Manage a document |
| GET | `/api/documents/<id>/versions/` | List version history |
| POST | `/api/documents/<id>/versions/upload/` | Upload new version |
| GET/POST | `/api/documents/<id>/permissions/` | List or grant permissions |
| GET/PUT/DELETE | `/api/documents/<id>/permissions/<id>/` | Manage a permission |

Full interactive docs at **`/api/docs/`** (Swagger UI).

---

## Getting Started

### With Docker (recommended)

```bash
# 1. Clone the repo
git clone https://github.com/codebyflavio/docmanager-api.git
cd docmanager-api

# 2. Copy env file
cp .env.example .env

# 3. Start services
docker compose up --build

# 4. Apply migrations (first time only)
docker compose exec api python manage.py migrate
docker compose exec api python manage.py createsuperuser
```

API available at **http://localhost:8000**

### Without Docker

```bash
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env   # edit DB credentials
python manage.py migrate
python manage.py runserver
```

---

## Running Tests

```bash
pytest
```

---

## Author

**Flavio Rodrigues**  
[github.com/codebyflavio](https://github.com/codebyflavio) · flaviorodriguestrb@gmail.com
