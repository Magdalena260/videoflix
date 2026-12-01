# Videoflix Backend

Videoflix is a REST API for a video streaming application, developed as part of the Fullstack Developer training at Developer Akademie. It provides user authentication, email activation, password reset and HLS video streaming in 480p, 720p and 1080p.

## 1. Prerequisites

- [Git](https://git-scm.com/downloads/)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows/macOS), or Docker Engine with Docker Compose v2 (Linux)
- The separately supplied Videoflix frontend, if browser-based testing is desired

Start Docker Desktop or the Docker Engine before continuing. Verify the installation in a terminal:

```bash
git --version
docker --version
docker compose version
```

Python, PostgreSQL, Redis and FFmpeg are provided through the Docker setup. No separate local Python environment is required.

## 2. Installation and startup

### Step 1: Clone the repository

Open a terminal and run:

```bash
git clone https://github.com/Magdalena260/videoflix.git
cd videoflix
```

Run all subsequent Docker commands from this directory, which contains `docker-compose.yml`.

### Step 2: Create the environment file

On macOS, Linux or Git Bash:

```bash
cp .env.template .env
```

On Windows PowerShell, use this command instead:

```powershell
Copy-Item .env.template .env
```

Only perform this step for a new installation. Do not overwrite an existing `.env` file.

### Step 3: Configure the environment

Open `.env` in a text editor. Keep all existing variable names and replace placeholder values. The following is an example configuration for a fresh local installation. Merge these values into the copied template rather than deleting other variables that may be present.

```dotenv
SECRET_KEY=replace_with_a_unique_random_secret
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=http://127.0.0.1:5500,http://localhost:5500

DB_NAME=videoflix_db
DB_USER=videoflix_user
DB_PASSWORD=replace_with_a_local_database_password
DB_HOST=db
DB_PORT=5432

REDIS_LOCATION=redis://redis:6379/1
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_DB=0

DJANGO_SUPERUSER_USERNAME=admin
DJANGO_SUPERUSER_PASSWORD=replace_with_a_secure_admin_password
DJANGO_SUPERUSER_EMAIL=admin@example.com

FRONTEND_URL=http://127.0.0.1:5500
USE_SMTP=False
EMAIL_HOST=smtp.example.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_USE_SSL=False
EMAIL_HOST_USER=your_email_user
EMAIL_HOST_PASSWORD=your_email_password
DEFAULT_FROM_EMAIL=noreply@videoflix.local
```

Replace the secret key and both password placeholders before starting. To generate a random secret using Docker (no local Python installation required), run:

```bash
docker run --rm python:3.12-slim python -c "import secrets; print(secrets.token_urlsafe(64))"
```

Copy the generated value into `SECRET_KEY`. The example SMTP credentials are unused when `USE_SMTP=False`. Never commit `.env` or real credentials to Git.

The database and Redis hostnames refer to Docker services, not the host computer. Use the same database credentials for the backend and PostgreSQL; preserve any corresponding variables in the original template.

### Step 4: Build and start the backend

```bash
docker compose up -d --build
```

This builds the backend image and starts the services defined in the supplied Compose configuration, including PostgreSQL, Redis and the background worker. The initial build may take several minutes.

The supplied entrypoint handles initial database setup and creates a Django superuser if one does not already exist. Check the service status and startup logs:

```bash
docker compose ps
docker compose logs --tail=100 web
```

Wait until startup has completed. Then verify the Django configuration:

```bash
docker compose exec web python manage.py check
```

If migrations need to be applied manually, run:

```bash
docker compose exec web python manage.py migrate
```

### Step 5: Open the application

| Service | Address |
| --- | --- |
| Django Admin | http://127.0.0.1:8000/admin/ |
| Video API | http://127.0.0.1:8000/api/video/ |
| CSRF endpoint | http://127.0.0.1:8000/api/csrf/ |
| Frontend (started separately) | http://127.0.0.1:5500/ |

Log into Django Admin using the superuser username and password configured in `.env`. The video API requires authentication; an unauthenticated request is expected to return HTTP 401. The backend does not serve the frontend homepage.

If the admin account already exists, changing its password in `.env` does not reset its database password. To reset it manually:

```bash
docker compose exec web python manage.py changepassword admin
```

Replace `admin` if a different username was configured.

## 3. Start the frontend

The frontend is provided separately by Developer Akademie and is intentionally not included in this backend repository.

1. Open the supplied frontend folder in VS Code.
2. Install the Live Server extension if needed.
3. Ensure its API base URL points to `http://127.0.0.1:8000/api/`.
4. Open the frontend's `index.html` using Live Server on port 5500.
5. Navigate to `http://127.0.0.1:5500/` in your browser.

Use `127.0.0.1` consistently for both frontend and backend instead of mixing it with `localhost`. This is important for cookie authentication. If a different frontend origin is used, update the relevant CORS, CSRF and frontend URL configuration accordingly.

## 4. Email activation and password reset

### Local development (no SMTP account required)

By default, the project uses Django's console email backend. Activation and password reset emails are generated in HTML and plain-text formats and written to the backend logs rather than delivered to an external inbox.

To view them, open a second terminal in the backend directory:

```bash
docker compose logs -f web
```

Register a new user through the frontend. Copy the complete activation URL from the logs into the browser address bar. After activating the account, log in with the registered credentials.

For password reset, request a reset through the frontend, retrieve the reset URL from the same logs, and choose a new password. Press Ctrl+C to exit the log viewer; this does not stop the containers.

### Optional external SMTP delivery

To enable external email delivery, update the corresponding values in `.env` with valid credentials from your email provider:

```dotenv
USE_SMTP=True
EMAIL_HOST=smtp.example.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_USE_SSL=False
EMAIL_HOST_USER=your_email_user
EMAIL_HOST_PASSWORD=your_email_password
DEFAULT_FROM_EMAIL=your_sender_address
```

These are placeholders, not working SMTP credentials. Use the host, port and encryption settings required by your provider. Do not enable both TLS and SSL simultaneously.

Apply the updated environment configuration:

```bash
docker compose up -d --force-recreate web
```

External SMTP delivery requires valid provider credentials and has not been verified with a live mailbox. Local email generation and the activation/reset flows have been tested.

## 5. Add videos and test streaming

A fresh installation does not include sample videos or the developer's local database.

1. Open Django Admin at `http://127.0.0.1:8000/admin/`.
2. Sign in with the configured superuser credentials.
3. Open the Video model and add a new video.
4. Enter a title, description and category; upload a thumbnail and an MP4 video file.
5. Save the video. A Django signal schedules the FFmpeg conversion jobs through Django RQ.
6. Wait for the background worker to finish the 480p, 720p and 1080p conversions.
7. Sign in through the frontend, select the uploaded video and start playback.

Check the background processing logs with:

```bash
docker compose logs --tail=100
docker compose logs -f
```

The backend creates HLS playlists (`index.m3u8`) and transport stream segments (`.ts`) for each resolution. Video files must finish processing before their HLS streams are available. Exit the log viewer with Ctrl+C.

## 6. API endpoints

### Authentication

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/api/register/` | Register a new user |
| GET | `/api/activate/{uidb64}/{token}/` | Activate an account |
| POST | `/api/login/` | Sign in and set HTTP-only JWT cookies |
| POST | `/api/logout/` | Invalidate refresh token and clear authentication cookies |
| POST | `/api/token/refresh/` | Refresh access token |
| POST | `/api/password_reset/` | Request a password reset email |
| POST | `/api/password_confirm/{uidb64}/{token}/` | Confirm a new password |
| GET | `/api/csrf/` | Retrieve CSRF token |
| GET | `/api/me/` | Retrieve current user |

### Video streaming

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/video/` | List video metadata |
| GET | `/api/video/{movie_id}/{resolution}/index.m3u8` | Retrieve HLS playlist |
| GET | `/api/video/{movie_id}/{resolution}/{segment}/` | Retrieve HLS video segment |

Supported resolutions: `480p`, `720p`, `1080p`.

For API testing with Postman, use `http://127.0.0.1:8000` as the base URL. Register and activate a user before logging in. Preserve the access and refresh cookies returned by login. For unsafe requests that enforce CSRF protection (including logout and token refresh), first retrieve `/api/csrf/`, retain its cookie and send the corresponding token in the `X-CSRFToken` header. The streaming endpoints require JWT authentication.

Example registration request (`POST /api/register/` with `Content-Type: application/json`):

```json
{
  "email": "viewer@example.com",
  "password": "LocalTestPassword!2026",
  "confirmed_password": "LocalTestPassword!2026"
}
```

Example login request (`POST /api/login/`):

```json
{
  "email": "viewer@example.com",
  "password": "LocalTestPassword!2026"
}
```

These credentials are examples for a newly registered local test user, not an existing account.

## 7. Run automated tests

With the Docker services running, execute:

```bash
docker compose exec web python manage.py test
```

Recorded development results:

- 38 automated tests passed.
- 97.42% combined application code coverage (excluding tests and migrations).
- 100% measured coverage of the content application under the same exclusions.

To reproduce the coverage report, install the development-only coverage tool inside the running web container and run:

```bash
docker compose exec web pip install coverage
docker compose exec web coverage run --source=auth_app,content --omit='*/tests.py,*/migrations/*' manage.py test
docker compose exec web coverage report -m
```

The coverage tool is optional and is not required for normal application startup. Unit tests mock external processing where appropriate; coverage does not replace live SMTP or end-to-end playback checks.

## 8. Useful Docker commands

| Task | Command |
| --- | --- |
| Start existing services | `docker compose up -d` |
| Build and start | `docker compose up -d --build` |
| List services | `docker compose ps` |
| View logs | `docker compose logs -f` |
| View backend logs | `docker compose logs -f web` |
| Run Django checks | `docker compose exec web python manage.py check` |
| Apply migrations | `docker compose exec web python manage.py migrate` |
| Run tests | `docker compose exec web python manage.py test` |
| Stop services temporarily | `docker compose stop` |
| Remove containers and networks | `docker compose down` |

To apply changed dependencies in `requirements.txt`, rebuild the image:

```bash
docker compose up -d --build
```

Do not use `docker compose down -v` unless you intentionally want to remove Docker-managed volumes and their stored data.

## 9. Troubleshooting

| Problem | Solution |
| --- | --- |
| Cannot connect to Docker | Start Docker Desktop or the Docker Engine and run `docker compose version`. |
| Environment file missing | Copy `.env.template` to `.env` in the repository root and configure it. |
| Port 8000 already in use | Stop the other local service using port 8000 before starting Videoflix. |
| Database connection error | Verify the database variables and inspect `docker compose logs`. On an existing database, changing environment credentials alone does not change the stored database user password. |
| Entrypoint script not found | Check that `backend.entrypoint.sh` uses LF line endings, particularly on Windows. Do not change the supplied script logic. |
| Activation email not received | For local setup, retrieve the link from `docker compose logs -f web`. With SMTP enabled, verify provider credentials and settings. |
| Video not available | Check that the conversion jobs have finished and inspect the worker logs. |
| Authentication or CSRF error | Use matching frontend/backend hostnames, retain cookies and provide the CSRF token when required. |

## 10. Technology stack and project structure

- Python, Django, Django REST Framework and Simple JWT
- PostgreSQL, Redis and Django RQ
- FFmpeg and HLS
- Docker and Docker Compose
- WhiteNoise

```text
videoflix/
├── auth_app/              # Authentication and email templates
├── content/               # Video models, streaming and conversion tasks
├── core/                  # Django project configuration
├── .env.template          # Environment variable template
├── backend.Dockerfile     # Supplied Docker image configuration
├── backend.entrypoint.sh  # Supplied startup script
├── docker-compose.yml     # Supplied service configuration
├── manage.py
├── requirements.txt
└── README.md
```

The supplied Docker configuration files should remain unchanged. The application is intended for local development and project assessment; production deployment is outside the scope of this submission.
