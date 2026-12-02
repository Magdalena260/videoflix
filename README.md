Videoflix Backend
Videoflix is a REST API for a video streaming application, developed as part of the Fullstack Developer training at Developer Akademie. It provides user authentication, email activation, password reset and HLS video streaming in 480p, 720p and 1080p.
1. Prerequisites
- Git
- Docker Desktop (Windows/macOS), or Docker Engine with Docker Compose v2 (Linux)
- The separately supplied Videoflix frontend, if browser-based testing is desired
Start Docker Desktop or the Docker Engine before continuing. Verify the installation in a terminal:
git --version
docker --version
docker compose version
Python, PostgreSQL, Redis and FFmpeg are provided through the Docker setup. No separate local Python environment is required.
2. Installation and startup
Step 1: Clone the repository
Open a terminal and run:
git clone https://github.com/Magdalena260/videoflix.git
cd videoflix
Run all subsequent Docker commands from this directory, which contains docker-compose.yml.
Step 2: Create the environment file
On macOS, Linux or Git Bash:
cp .env.template .env
On Windows PowerShell, use this command instead:
Copy-Item .env.template .env
Only perform this step for a new installation. Do not overwrite an existing .env file.
Step 3: Configure the environment
Open .env in a text editor. Keep all existing variable names and replace placeholder values. The following is an example configuration for a fresh local installation. Merge these values into the copied template rather than deleting other variables that may be present.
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
USE_SMTP=True
EMAIL_HOST=mail.gmx.net
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_USE_SSL=False
EMAIL_HOST_USER=your_email_user
EMAIL_HOST_PASSWORD=your_email_password
DEFAULT_FROM_EMAIL=your_sender_address
Replace the secret key and both password placeholders before starting. To generate a random secret using Docker (no local Python installation required), run:
docker run --rm python:3.12-slim python -c "import secrets; print(secrets.token_urlsafe(64))"
Copy the generated value into SECRET_KEY. For project assessment, configure valid SMTP credentials as described in section 4 before starting. The sender address should match the authenticated email account. Never commit .env or real credentials to Git.

The database and Redis hostnames refer to Docker services, not the host computer. Use the same database credentials for the backend and PostgreSQL; preserve any corresponding variables in the original template.
Step 4: Build and start the backend
docker compose up -d --build
This builds the backend image and starts the services defined in the supplied Compose configuration, including PostgreSQL, Redis and the background worker. The initial build may take several minutes.

The supplied entrypoint handles initial database setup and creates a Django superuser if one does not already exist. Check the service status and startup logs:
docker compose ps
docker compose logs --tail=100 web
Wait until startup has completed. Then verify the Django configuration:
docker compose exec web python manage.py check
If migrations need to be applied manually, run:
docker compose exec web python manage.py migrate
Step 5: Open the application
Service	Address
Django Admin	http://127.0.0.1:8000/admin/
Video API	http://127.0.0.1:8000/api/video/
CSRF endpoint	http://127.0.0.1:8000/api/csrf/
Frontend (started separately)	http://127.0.0.1:5500/


Log into Django Admin using the superuser username and password configured in .env. The video API requires authentication; an unauthenticated request is expected to return HTTP 401. The backend does not serve the frontend homepage.

If the admin account already exists, changing its password in .env does not reset its database password. To reset it manually:
docker compose exec web python manage.py changepassword admin
Replace admin if a different username was configured.
3. Start the frontend
The frontend is provided separately by Developer Akademie and is intentionally not included in this backend repository.
1. Open the supplied frontend folder in VS Code.
2. Install the Live Server extension if needed.
3. Ensure its API base URL points to http://127.0.0.1:8000/api/.
4. Open the frontend's index.html using Live Server on port 5500.
5. Navigate to http://127.0.0.1:5500/ in your browser.
Use 127.0.0.1 consistently for both frontend and backend instead of mixing it with localhost. This is important for cookie authentication. If a different frontend origin is used, update the relevant CORS, CSRF and frontend URL configuration accordingly.
4. Email activation and password reset
SMTP delivery (project assessment)
SMTP is enabled in the environment template. To send real activation and password reset emails, configure your own SMTP account in the private .env file. No working email credentials are included in this repository.

For example, with GMX, enable POP3/IMAP access in the email settings and create an app password under Account management > Login & Security > App passwords. Use the complete email address as the SMTP username.
USE_SMTP=True
EMAIL_HOST=mail.gmx.net
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_USE_SSL=False
EMAIL_HOST_USER=your_gmx_email_address
EMAIL_HOST_PASSWORD=your_gmx_app_password
DEFAULT_FROM_EMAIL=your_gmx_email_address
Replace these example values with your own valid credentials. Other SMTP providers may be used with their corresponding server and encryption settings. Do not enable both TLS and SSL simultaneously. Keep the existing database credentials and secret key unchanged when updating SMTP on an existing installation. Never commit .env or app passwords to Git.

Apply the updated environment configuration:
docker compose up -d --force-recreate web
Verify the active backend without displaying credentials:
docker compose exec web python manage.py shell -c "from django.conf import settings; print(settings.MAILERS['default']['BACKEND'])"
Expected output: django.core.mail.backends.smtp.EmailBackend.

Send a test email to your configured sender mailbox:
docker compose exec web python manage.py shell -c "from django.core.mail import send_mail; from django.conf import settings; print(send_mail('Videoflix SMTP Test', 'SMTP delivery test', settings.DEFAULT_FROM_EMAIL, [settings.DEFAULT_FROM_EMAIL], fail_silently=False))"
A return value of 1 indicates that the email was accepted for sending. Check the recipient mailbox, including the spam folder, to confirm delivery.

Register a new user through the frontend using a real email address that you can access. Open the activation email, follow its link and sign in. To test password reset, request a reset through the frontend, open the email link, set a new password and sign in again. Keep the local frontend running at the address configured in FRONTEND_URL.

SMTP delivery through GMX, activation email receipt and password reset followed by login were successfully tested during local development.
Console backend (optional local debugging only)
For debugging without external delivery, set USE_SMTP=False in .env, recreate the web container and inspect the logs:
docker compose up -d --force-recreate web
docker compose logs -f web
Activation and reset messages are printed to the logs instead of being delivered to an inbox. Press Ctrl+C to exit the log viewer. Restore USE_SMTP=True and recreate the web container before testing real email delivery.
5. Add videos and test streaming
A fresh installation does not include sample videos or the developer's local database.
1. Open Django Admin at http://127.0.0.1:8000/admin/.
2. Sign in with the configured superuser credentials.
3. Open the Video model and add a new video.
4. Enter a title, description and category; upload a thumbnail and an MP4 video file.
5. Save the video. A Django signal schedules the FFmpeg conversion jobs through Django RQ.
6. Wait for the background worker to finish the 480p, 720p and 1080p conversions.
7. Sign in through the frontend, select the uploaded video and start playback.
Check the background processing logs with:
docker compose logs --tail=100
docker compose logs -f
The backend creates HLS playlists (index.m3u8) and transport stream segments (.ts) for each resolution. Video files must finish processing before their HLS streams are available. Exit the log viewer with Ctrl+C.
6. API endpoints
Authentication
Method	Endpoint	Purpose
POST	/api/register/	Register a new user
GET	/api/activate/{uidb64}/{token}/	Activate an account
POST	/api/login/	Sign in and set HTTP-only JWT cookies
POST	/api/logout/	Invalidate refresh token and clear authentication cookies
POST	/api/token/refresh/	Refresh access token
POST	/api/password_reset/	Request a password reset email
POST	/api/password_confirm/{uidb64}/{token}/	Confirm a new password
GET	/api/csrf/	Retrieve CSRF token
GET	/api/me/	Retrieve current user


Video streaming
Method	Endpoint	Purpose
GET	/api/video/	List video metadata
GET	/api/video/{movie_id}/{resolution}/index.m3u8	Retrieve HLS playlist
GET	/api/video/{movie_id}/{resolution}/{segment}/	Retrieve HLS video segment


Supported resolutions: 480p, 720p, 1080p.

For API testing with Postman, use http://127.0.0.1:8000 as the base URL. Register and activate a user before logging in. Preserve the access and refresh cookies returned by login. For unsafe requests that enforce CSRF protection (including logout and token refresh), first retrieve /api/csrf/, retain its cookie and send the corresponding token in the X-CSRFToken header. The streaming endpoints require JWT authentication.

Example registration request (POST /api/register/ with Content-Type: application/json):
{
  "email": "your_real_test_email@example.com",
  "password": "LocalTestPassword!2026",
  "confirmed_password": "LocalTestPassword!2026"
}
Example login request (POST /api/login/):
{
  "email": "your_real_test_email@example.com",
  "password": "LocalTestPassword!2026"
}
These credentials are examples only. Replace the email with an actual mailbox you can access when testing SMTP delivery.
7. Run automated tests
With the Docker services running, execute:
docker compose exec web python manage.py test
Recorded development results:
- 38 automated tests passed.
- 97.42% combined application code coverage (excluding tests and migrations).
- 100% measured coverage of the content application under the same exclusions.
To reproduce the coverage report, install the development-only coverage tool inside the running web container and run:
docker compose exec web pip install coverage
docker compose exec web coverage run --source=auth_app,content --omit='*/tests.py,*/migrations/*' manage.py test
docker compose exec web coverage report -m
The coverage tool is optional and is not required for normal application startup. Unit tests mock external processing where appropriate; coverage does not replace live SMTP or end-to-end playback checks.
8. Useful Docker commands
Task	Command
Start existing services	docker compose up -d
Build and start	docker compose up -d --build
List services	docker compose ps
View logs	docker compose logs -f
View backend logs	docker compose logs -f web
Run Django checks	docker compose exec web python manage.py check
Apply migrations	docker compose exec web python manage.py migrate
Run tests	docker compose exec web python manage.py test
Stop services temporarily	docker compose stop
Remove containers and networks	docker compose down


To apply changed dependencies in requirements.txt, rebuild the image:
docker compose up -d --build
Do not use docker compose down -v unless you intentionally want to remove Docker-managed volumes and their stored data.
9. Troubleshooting
Problem	Solution
Cannot connect to Docker	Start Docker Desktop or the Docker Engine and run docker compose version.
Environment file missing	Copy .env.template to .env in the repository root and configure it.
Port 8000 already in use	Stop the other local service using port 8000 before starting Videoflix.
Database connection error	Verify the database variables and inspect docker compose logs. On an existing database, changing environment credentials alone does not change the stored database user password.
Entrypoint script not found	Check that backend.entrypoint.sh uses LF line endings, particularly on Windows. Do not change the supplied script logic.
Activation email not received	Check the spam folder, verify SMTP credentials and inspect docker compose logs --tail=100 web. Error 535 indicates rejected SMTP authentication; check the full username and app password.
Video not available	Check that the conversion jobs have finished and inspect the worker logs.
Authentication or CSRF error	Use matching frontend/backend hostnames, retain cookies and provide the CSRF token when required.


10. Technology stack and project structure
- Python, Django, Django REST Framework and Simple JWT
- PostgreSQL, Redis and Django RQ
- FFmpeg and HLS
- Docker and Docker Compose
- WhiteNoise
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
The supplied Docker configuration files should remain unchanged. The application is intended for local development and project assessment; production deployment is outside the scope of this submission.
