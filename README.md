---

# Videoflix – Backend Project

## Project Overview

Videoflix is a video streaming backend developed as part of
the Fullstack Developer training at Developer Akademie.

## Features

- User registration and email activation
- JWT authentication with HTTP-only cookies
- Login, logout and token refresh
- Password reset with time-limited tokens
- HTML and plain-text email templates
- Video management through Django Admin
- Automatic video conversion using FFmpeg
- HLS streaming in 480p, 720p and 1080p
- Protected video streaming endpoints
- PostgreSQL database
- Redis caching
- Background processing using Django RQ
- Docker-based development environment

## Technologies

- Python
- Django
- Django REST Framework
- Simple JWT
- PostgreSQL
- Redis
- Django RQ
- FFmpeg
- Docker
- WhiteNoise

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| POST | /api/register/ | Register user |
| GET | /api/activate/{uid}/{token}/ | Activate account |
| POST | /api/login/ | Login |
| POST | /api/logout/ | Logout |
| POST | /api/token/refresh/ | Refresh access token |
| GET | /api/csrf/ | Retrieve CSRF token |
| GET | /api/me/ | Retrieve current user |
| POST | /api/password_reset/ | Request password reset |
| POST | /api/password_confirm/{uid}/{token}/ | Reset password |
| GET | /api/video/ | Retrieve video list |
| GET | /api/video/{id}/{resolution}/index.m3u8 | HLS manifest |
| GET | /api/video/{id}/{resolution}/{segment}/ | Video segment |

## Email Configuration

The default local development configuration uses Django's
console email backend.

Activation and password reset emails can be accessed using:

```bash
docker compose logs --tail=150 web
```

To enable SMTP delivery, configure valid SMTP credentials
in the .env file and set USE_SMTP=True.

SMTP delivery requires valid credentials and has not yet
been tested with an external email server.

Never commit real credentials to GitHub.

## Automated Tests

Run the authentication and video API tests:

```bash
docker compose exec web python manage.py test auth_app content
```

Development test results:

- 22 authentication tests passed
- 8 video API tests passed
- 30 tests passed in total

## Code Quality

The backend was checked using Flake8:

```bash
flake8 auth_app content core --exclude=migrations,__pycache__ --max-line-length=79
```

The latest Flake8 check reported no violations.

## Frontend

The provided Videoflix frontend runs separately from
the backend.

Local development addresses:

- Backend: http://127.0.0.1:8000
- Frontend: http://127.0.0.1:5500
