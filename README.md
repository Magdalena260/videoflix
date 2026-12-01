# Videoflix - Docker Setup

This Docker setup is intended to simplify development and project assessment. The following instructions are an English translation of the Developer Akademie setup guide.

Before using it, watch the introductory [videos](https://developer-akademie.teachable.com/courses/enrolled/1656501).

## Table of Contents

- [Requirements](#requirements)
- [Quickstart](#quickstart)
  - [Project setup](#project-setup)
  - [Configuring settings.py](#configuring-settingspy)
- [Usage](#usage)
  - [Environment variables](#environment-variables)
  - [Migrations in Docker](#migrations-in-docker)
  - [requirements.txt](#requirementstxt)
- [Troubleshooting](#troubleshooting)
- [Videoflix – Backend Project](#videoflix--backend-project)

## Requirements

- **Docker** with **Docker Compose** installed. See the [installation guide](https://docs.docker.com/compose/install/). The project is fully containerized.
- **Git** installed. See the [installation guide](https://git-scm.com/downloads/). Git is required to download the project.

## Quickstart

> [!CAUTION]
> Follow the setup instructions carefully. Changing the basic configuration may prevent the project from starting.
>
> You may change values or add variables in `.env`, but do not delete existing variables or rename them.
>
> Preserve the required configuration in `settings.py`.
>
> Do not modify `backend.Dockerfile`, `docker-compose.yml` or `backend.entrypoint.sh`.
>
> Additional packages and settings may be added as required. Keep `requirements.txt` up to date.

Create the environment file from the provided template using Git Bash (new installations only):

```bash
cp .env.template .env
```

> [!IMPORTANT]
> Replace placeholder values with appropriate values for your environment. Do not overwrite an existing `.env`.

### Project setup

The original setup instructions for creating the project are:

- Create and activate a virtual environment.
- Install Django, Django REST Framework, django-rq, django-redis, gunicorn, psycopg2-binary, python-dotenv and whitenoise.
- Update `requirements.txt`.
- Create the Django project in the current directory with the project name `core`.

These initial development steps have already been completed in this repository.

### Configuring settings.py

The following configuration examples are from the original setup guide. They are illustrative excerpts, not a replacement for the existing project settings. Ellipses indicate omitted settings that must be retained.

```python
# settings.py

from pathlib import Path
# Two new lines
import os
from dotenv import load_dotenv

load_dotenv()
...

# Change the following line
SECRET_KEY = os.environ['SECRET_KEY']

# Add two lines
ALLOWED_HOSTS = os.environ.get("ALLOWED_HOSTS", default="localhost").split(",")
CSRF_TRUSTED_ORIGINS = os.environ.get("CSRF_TRUSTED_ORIGINS", default="http://localhost:4200").split(",")

# Add django-rq to installed apps
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django_rq', # New line
]

# Add WhiteNoise middleware
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware', # New line
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

...

# Configure the database, Redis and the RQ worker

# Replace the DATABASES setting
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("DB_NAME", default="videoflix_db"),
        "USER": os.environ.get("DB_USER", default="videoflix_user"),
        "PASSWORD": os.environ.get("DB_PASSWORD", default="supersecretpassword"),
        "HOST": os.environ.get("DB_HOST", default="db"),
        "PORT": os.environ.get("DB_PORT", default=5432)
    }
}

# Add the Redis and RQ configuration
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": os.environ.get("REDIS_LOCATION", default="redis://redis:6379/1"),
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient"
        },
        "KEY_PREFIX": "videoflix"
    }
}

RQ_QUEUES = {
    'default': {
        'HOST': os.environ.get("REDIS_HOST", default="redis"),
        'PORT': os.environ.get("REDIS_PORT", default=6379),
        'DB': os.environ.get("REDIS_DB", default=0),
        'DEFAULT_TIMEOUT': 900,
        'REDIS_CLIENT_KWARGS': {},
    },
}

...

# Update static and media file configuration
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "static"

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

...

```

Build and start the project:

```bash
docker compose up --build
```

Alternatively, use `docker-compose up --build` with the legacy Compose command. Open the backend at `http://localhost:8000`.

## Usage

### Environment variables

All required environment variables are stored in `.env`.

> [!IMPORTANT]
> Do not rename existing environment variables, as this may prevent project assessment. Change their values where appropriate.

The entrypoint creates a superuser if one does not already exist, using `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_PASSWORD` and `DJANGO_SUPERUSER_EMAIL`.

| Name | Type | Description | Example or default | Mandatory in original guide |
| --- | --- | --- | --- | --- |
| `DJANGO_SUPERUSER_USERNAME` | str | Admin username | `admin` | |
| `DJANGO_SUPERUSER_PASSWORD` | str | Admin password; choose a secure value | `adminpassword` (example only) | |
| `DJANGO_SUPERUSER_EMAIL` | str | Admin email address | `admin@example.com` | |
| `SECRET_KEY` | str | Long, random, confidential Django signing key | Set locally | x |
| `DEBUG` | bool | Debug mode; disable in production | `True` | |
| `ALLOWED_HOSTS` | list[str] | Allowed hostnames | `localhost` | |
| `CSRF_TRUSTED_ORIGINS` | list[str] | Trusted CSRF origins | `http://localhost:4200` | |
| `DB_NAME` | str | PostgreSQL database name | `your_database_name` | x |
| `DB_USER` | str | PostgreSQL username | `your_database_user` | x |
| `DB_PASSWORD` | str | PostgreSQL password | `your_database_password` | x |
| `DB_HOST` | str | Database hostname | `db` | |
| `DB_PORT` | int | Database port | `5432` | |
| `REDIS_LOCATION` | str | Redis cache location | `redis://redis:6379/1` | |
| `REDIS_HOST` | str | Redis hostname | `redis` | |
| `REDIS_PORT` | int | Redis port | `6379` | |
| `REDIS_DB` | int | Redis database index | `0` | |
| `EMAIL_HOST` | str | SMTP server address | `smtp.example.com` | x |
| `EMAIL_PORT` | int | SMTP server port | `587` | |
| `EMAIL_USE_TLS` | bool | Enable TLS for email | `True` | |
| `EMAIL_USE_SSL` | bool | Enable SSL for email | `False` | |
| `EMAIL_HOST_USER` | str | SMTP account username | `your_email_user` | x |
| `EMAIL_HOST_PASSWORD` | str | SMTP account password | `your_email_password` | x |
| `DEFAULT_FROM_EMAIL` | str | Sender email address | SMTP account address | |

SMTP credentials are required for external email delivery, not for the local console email backend. See the project-specific email configuration below.

### Migrations in Docker

Database changes can be applied in two ways:

1. Rebuild the containers (not recommended solely for migrations): stop the foreground Compose process with Ctrl+C and run `docker compose up --build` again.
2. Prefer running migrations directly inside the web container:

```bash
docker compose exec web python manage.py makemigrations
docker compose exec web python manage.py migrate
```

### requirements.txt

Application dependencies are listed in [requirements.txt](./requirements.txt). Rebuild the application to update dependencies inside Docker.

To list top-level installed packages without their dependencies, run:

```bash
pip list --not-required
```

## Troubleshooting

### Docker cannot retrieve the PostgreSQL image

If Docker reports an error connecting to the Docker Desktop Linux engine when retrieving `postgres:latest`, ensure Docker Desktop is running.

### Entrypoint file not found

If the container reports `exec ./backend.entrypoint.sh: no such file or directory` and exits with code 255, ensure `backend.entrypoint.sh` uses LF line endings. Do not change the supplied script logic.

### Database migration fails during container startup

The original setup guide suggests running migrations in a temporary container using the actual backend image name. Its example commands are:

```bash
docker run --rm web python manage.py makemigrations
docker run --rm web python manage.py migrate
```

These examples require the correct image name and database connectivity. For this Compose project, prefer the migration commands above when the web service is running. If the service cannot start, inspect its logs before attempting recovery.

---

# Videoflix – Backend Project

## Project Overview

Videoflix is a video streaming backend developed as part of the Fullstack Developer training at Developer Akademie.

## Features

- User registration and email activation
- JWT authentication with HTTP-only cookies
- Login, logout and token refresh
- Password reset with time-limited tokens
- HTML and plain-text email templates
- Video management through Django Admin
- Automatic video conversion using FFmpeg
- HLS streaming in 480p, 720p and 1080p
- Protected video streaming API endpoints
- PostgreSQL database
- Redis cache configuration
- Background processing using Django RQ
- Docker-based development environment

## Technologies

Python, Django, Django REST Framework, Simple JWT, PostgreSQL, Redis, Django RQ, FFmpeg, Docker and WhiteNoise.

## Running the Backend

Copy the provided environment template to `.env` and configure the values for your local environment. Keep all existing environment variable names. Use a unique secret key and never commit real credentials.

```bash
cp .env.template .env
docker compose up -d --build
```

On Windows PowerShell, use `Copy-Item .env.template .env` instead of `cp` if preferred. Only create `.env` from the template when setting up a new environment; do not overwrite an existing configuration.

- Backend: `http://127.0.0.1:8000`
- Django Admin: `http://127.0.0.1:8000/admin/`
- Provided frontend (separate project, Live Server): `http://127.0.0.1:5500`

Use the same hostname for the frontend and backend during local development. Upload a video and a thumbnail through Django Admin to create video content. The RQ worker schedules FFmpeg conversion for the three supported resolutions. Wait until conversion is complete before starting playback.

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| POST | `/api/register/` | Register user |
| GET | `/api/activate/{uid}/{token}/` | Activate account |
| POST | `/api/login/` | Login |
| POST | `/api/logout/` | Logout |
| POST | `/api/token/refresh/` | Refresh access token |
| GET | `/api/csrf/` | Retrieve CSRF token |
| GET | `/api/me/` | Retrieve current user |
| POST | `/api/password_reset/` | Request password reset |
| POST | `/api/password_confirm/{uid}/{token}/` | Reset password |
| GET | `/api/video/` | Retrieve video list |
| GET | `/api/video/{id}/{resolution}/index.m3u8` | HLS manifest |
| GET | `/api/video/{id}/{resolution}/{segment}/` | Video segment |

Supported resolutions: `480p`, `720p`, `1080p`.

Video endpoints require authentication. Cookie-authenticated unsafe requests that enforce CSRF protection require a valid CSRF token. Retrieve the token using `/api/csrf/` and send it in the `X-CSRFToken` header with the corresponding cookies when required.

## Email Configuration

Local development defaults to Django's console email backend. Activation and password reset messages are generated in HTML and plain-text formats. Their links can be retrieved using:

```bash
docker compose logs --tail=150 web
```

Additional environment variables:

| Variable | Local default | Description |
| --- | --- | --- |
| `USE_SMTP` | `False` | Switch between console and SMTP email backends |
| `FRONTEND_URL` | `http://127.0.0.1:5500` | Base URL for activation and password reset links |

To enable SMTP delivery, configure valid SMTP credentials using the existing email environment variables, set `DEFAULT_FROM_EMAIL` to an appropriate sender address and set `USE_SMTP=True`. Recreate the web container to apply environment changes.

```bash
docker compose up -d --force-recreate web
```

External SMTP delivery has not yet been verified. Local email generation, activation and password reset have been tested. Local URLs and SVG images may not be accessible or displayed in external email clients.

## Automated Tests

```bash
docker compose exec web python manage.py test auth_app content
```

Latest recorded development test results before the final configuration changes:

- 22 authentication tests passed
- 8 video API tests passed
- 30 tests passed in total

The tests use a separate test database. Email tests use an in-memory email backend and video API tests use temporary media storage. The test pass rate is not a code coverage measurement.

## Code Quality

Flake8 can be installed locally as a development tool:

```bash
pip install flake8
flake8 auth_app content core --exclude=migrations,__pycache__ --max-line-length=79
```

The latest recorded Flake8 check reported no violations.

Additional checks:

```bash
docker compose exec web python manage.py check
docker compose exec web python manage.py makemigrations --check --dry-run
```

## Security and Local Development

Keep `.env` out of version control. The supplied example values are intended for local development only. Replace default passwords, configure secure email credentials and disable debug mode before any public deployment. The provided frontend is maintained separately from this backend repository.
