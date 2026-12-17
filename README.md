
# Project Manager API

A Flask REST API designed to help software engineering students organize
their development projects and track their progress.

Users can register, authenticate, and create, view, update, and delete
their own projects. The API enforces resource ownership and role-based
access while providing consistent validation and error responses.

This project is currently under active development as part of the
BE106 Backend Project course.

## Features

- User registration and password hashing
- JWT authentication with token expiration
- Protected routes and role-based access
- User profile retrieval and updates
- Full CRUD operations for projects
- Resource ownership enforcement
- Request validation and consistent JSON error responses
- Paginated project collections
- Environment-specific configuration
- Database schema management through migrations
- Containerized application using Docker and Gunicorn
- PostgreSQL with persistent storage through Docker Compose
- SQLite support for local development

## Technology Stack

| Technology | Purpose |
|------------|---------|
| Python 3.14 | Programming language |
| Flask | REST API framework |
| Flask-SQLAlchemy | ORM integration |
| SQLAlchemy | Database models and queries |
| Flask-Migrate | Database schema migrations |
| Alembic | Migration management |
| SQLite | Local development database |
| PostgreSQL 16 | Containerized database |
| Psycopg | PostgreSQL database driver |
| PyJWT | JWT authentication |
| Werkzeug | Password hashing and verification |
| python-dotenv | Environment variable loading |
| Gunicorn | Production WSGI server |
| Docker | Application containerization |
| Docker Compose | Multi-container application management |
| Git | Version control |

## Project Structure

```text
project-manager-api/
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── extensions.py
│   ├── models.py
│   ├── validation.py
│   ├── auth/
│   │   ├── __init__.py
│   │   ├── decorators.py
│   │   └── routes.py
│   └── main/
│       ├── __init__.py
│       ├── health.py
│       └── routes.py
├── docs/
│   └── CRUD_WALKTHROUGH.md
├── migrations/
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── LICENSE
├── README.md
├── requirements.txt
└── wsgi.py
```

- `app/__init__.py` — Application factory, blueprint registration,
  and global HTTP error handling.
- `app/config.py` — Development, testing, and production configuration.
- `app/extensions.py` — SQLAlchemy and Flask-Migrate extension instances.
- `app/models.py` — User and Project database models and relationships.
- `app/validation.py` — Shared JSON request validation.
- `app/auth/routes.py` — Registration, login, profile management,
  and admin access.
- `app/auth/decorators.py` — JWT verification and route protection.
- `app/main/health.py` — Application health and connectivity endpoints.
- `app/main/routes.py` — Project CRUD, ownership enforcement,
  validation, and pagination.
- `docs/` — Additional project documentation.
- `migrations/` — Database schema migration history.
- `Dockerfile` — Application image and Gunicorn startup configuration.
- `docker-compose.yml` — Application and PostgreSQL service configuration.
- `.dockerignore` — Excludes unnecessary and sensitive files from
  Docker builds.
- `requirements.txt` — Pinned Python dependencies.
- `wsgi.py` — Application entry point and environment selection.

## Data Models

### User

| Field | Description |
|-------|-------------|
| id | Primary key |
| email | Unique user email |
| password_hash | Hashed password |
| created_at | Account creation timestamp |
| role | User access role, defaults to user |

### Project

| Field | Description |
|-------|-------------|
| id | Primary key |
| name | Project name |
| description | Project description |
| priority | Project priority |
| status | Project status |
| user_id | Foreign key referencing the owning user |
| created_at | Project creation timestamp |

Users and projects have a one-to-many relationship. Each project
belongs to one user, and each user can own multiple projects.

Project ownership is determined by the authenticated user rather
than a user ID supplied by the client.

## Getting Started

The application supports two execution environments:

- Docker Compose with PostgreSQL
- Local Python virtual environment with SQLite

Docker Compose is the recommended setup method.

### Clone the Repository

```bash
git clone https://github.com/ashlynwilliams1206/project-manager-api.git
cd project-manager-api
```

While Unit 4 is under development, switch to the Docker feature branch:

```bash
git switch feature/unit-4-docker
```

### Environment Configuration

Create a local environment file from the provided template:

```bash
cp .env.example .env
```

Replace the secret and password placeholders with securely generated
values.

Random hexadecimal values can be generated using:

```bash
openssl rand -hex 32
```

Generate separate values for the JWT secret and PostgreSQL password.

| Variable | Description |
|----------|-------------|
| JWT_SECRET | Secret used to sign and verify JWTs |
| JWT_LIFETIME_SECONDS | Token lifetime in seconds, defaults to 3600 |
| DATABASE_URL | Database connection URI |
| POSTGRES_USER | PostgreSQL username |
| POSTGRES_PASSWORD | PostgreSQL password |
| POSTGRES_DB | PostgreSQL database name |
| APP_ENV | Application configuration selected at startup |
| PORT | Gunicorn listening port, defaults to 5000 |

For local development, DATABASE_URL can be set to:

```dotenv
DATABASE_URL=sqlite:///dev.db
```

Docker Compose overrides DATABASE_URL inside the web container with
a PostgreSQL connection URI using the db service name:

```text
postgresql+psycopg://user:password@db:5432/database
```

Development uses SQLite by default when DATABASE_URL is omitted.
Testing and production require an explicit database URI.

JWT_SECRET is required in all three environments.

Keep .env local. It is excluded from version control and Docker
builds, while .env.example is tracked as a configuration template.

## Running with Docker Compose

### Prerequisites

- Docker
- Docker Compose
- Git

Verify Docker and Docker Compose are installed:

```bash
docker --version
docker compose version
```

### Build and Start

From the project root:

```bash
docker compose up --build -d
```

Docker Compose starts two services:

| Service | Description |
|---------|-------------|
| web | Flask API running through Gunicorn |
| db | PostgreSQL 16 database |

The web service waits for the PostgreSQL health check to pass
before starting.

Both services communicate through an internal Docker network.
PostgreSQL does not require a published host port.

Verify the services are running:

```bash
docker compose ps
```

Inspect application and database logs:

```bash
docker compose logs --tail=30 web db
```

### Database Initialization

Apply the existing database migrations inside the web container:

```bash
docker compose exec web flask --app wsgi db upgrade
```

Verify the current migration revision:

```bash
docker compose exec web flask --app wsgi db current
```

The application is available at:

http://127.0.0.1:5001

### Verify Application Health

```bash
curl -i http://127.0.0.1:5001/health
```

Expected status: 200 OK

```json
{
  "status": "ok"
}
```

The health endpoint confirms that the application is running.
Database connectivity and schema initialization can be verified
through the migration commands and database-backed API requests.

### Stop and Restart

Stop and remove the containers:

```bash
docker compose down
```

Restart the services:

```bash
docker compose up -d
```

PostgreSQL data is persisted through the postgres_data named volume.
Removing and recreating the containers does not remove stored
users or projects.

Do not use docker compose down -v unless you intend to delete
the database volume and its stored data.

## Local Development

### Prerequisites

- Python 3.14.8
- Git

### Installation

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

Ensure .env has been created and contains a valid JWT_SECRET
and the local SQLite DATABASE_URL.

### Database Initialization

Apply the existing migrations:

```bash
flask --app wsgi db upgrade
```

### Running the Application

Start the Flask development server:

```bash
flask --app wsgi run
```

The local development API is available at:

http://127.0.0.1:5000

Verify that the application is running:

```bash
curl -i http://127.0.0.1:5000/health
```

The local SQLite database and the Docker Compose PostgreSQL
database are separate and do not automatically share records.

## API Endpoints

### Public Endpoints

| Method | Endpoint | Description | Success Status |
|--------|----------|-------------|----------------|
| GET | `/health` | Check API availability | 200 |
| GET | `/main/ping` | Verify application connectivity | 200 |
| POST | `/users` | Register a new user | 201 |
| POST | `/login` | Authenticate and receive a JWT | 200 |

### Protected Endpoints

| Method | Endpoint | Description | Success Status |
|--------|----------|-------------|----------------|
| GET | `/profile` | Retrieve the authenticated user's profile | 200 |
| PATCH | `/profile` | Update the authenticated user's email | 200 |
| GET | `/admin/status` | Verify administrative access | 200 |
| POST | `/projects` | Create a project | 201 |
| GET | `/projects` | List owned projects | 200 |
| GET | `/projects/<id>` | Retrieve an owned project | 200 |
| PATCH | `/projects/<id>` | Update an owned project | 200 |
| DELETE | `/projects/<id>` | Delete an owned project | 204 |

The admin status endpoint requires the admin role in addition
to a valid JWT.

## Authentication

Passwords are hashed before being stored in the database.

Upon successful login, the API issues a JWT containing the
user ID, role, and expiration time. Tokens are signed using
the HS256 algorithm.

Protected endpoints require the following HTTP header:

```http
Authorization: Bearer <token>
```

Missing, invalid, or expired tokens return HTTP 401.

Authenticated users without the required permissions receive
HTTP 403.

Project ownership is enforced when retrieving, updating,
or deleting individual projects. Project collections are
filtered by the authenticated user's ID.

## API Usage

The following examples use the Docker Compose host port.
For local development, replace port 5001 with port 5000.

### Register a User

```bash
curl -i -X POST http://127.0.0.1:5001/users \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"ExamplePass123!"}'
```

Expected status: 201 Created.

Use a different email if the example account already exists.

### Log In

```bash
curl -i -X POST http://127.0.0.1:5001/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"ExamplePass123!"}'
```

Expected status: 200 OK.

Copy the returned token into a local shell variable:

```bash
TOKEN="your_jwt_here"
```

### Create a Project

```bash
curl -i -X POST http://127.0.0.1:5001/projects \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Example Project",
    "description": "Test project creation",
    "priority": "high",
    "status": "in_progress"
  }'
```

Expected status: 201 Created.

### List Projects

```bash
curl -i http://127.0.0.1:5001/projects \
  -H "Authorization: Bearer $TOKEN"
```

Expected status: 200 OK.

### Retrieve a Project

```bash
curl -i http://127.0.0.1:5001/projects/1 \
  -H "Authorization: Bearer $TOKEN"
```

Expected status: 200 OK.

Use the actual ID returned when creating the project.

### Update a Project

```bash
curl -i -X PATCH http://127.0.0.1:5001/projects/1 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"status":"completed"}'
```

Expected status: 200 OK.

### Delete a Project

```bash
curl -i -X DELETE http://127.0.0.1:5001/projects/1 \
  -H "Authorization: Bearer $TOKEN"
```

Expected status: 204 No Content.

## Pagination

The project collection endpoint supports pagination using
the following query parameters:

| Parameter | Default | Accepted Values |
|-----------|---------|-----------------|
| page | 1 | Integers greater than or equal to 1 |
| per_page | 10 | Integers from 1 to 50 |

Example:

```bash
curl -i "http://127.0.0.1:5001/projects?page=1&per_page=5" \
  -H "Authorization: Bearer $TOKEN"
```

Collection responses include the project items and pagination
metadata:

```json
{
  "items": [],
  "page": 1,
  "pages": 0,
  "per_page": 5,
  "total": 0
}
```

Projects are ordered by ID in ascending order.

## Validation and Error Responses

The API validates request data and returns a consistent JSON
error structure:

```json
{
  "code": "validation_error",
  "message": "Invalid project data",
  "details": {
    "name": "Field is required and must be a non-empty string"
  }
}
```

Common HTTP error statuses include:

| Status | Description |
|--------|-------------|
| 400 Bad Request | Invalid request data |
| 401 Unauthorized | Missing or invalid authentication |
| 403 Forbidden | Insufficient permissions or ownership |
| 404 Not Found | Resource does not exist |
| 405 Method Not Allowed | Unsupported HTTP method |
| 409 Conflict | Duplicate email address |
| 500 Internal Server Error | Unexpected server error |

## Database Migrations

This project uses SQLAlchemy for database models and Flask-Migrate
for database schema management.

Migration scripts are tracked in version control to maintain
a consistent database schema across environments.

### Local Development

When making changes to database models, generate a migration:

```bash
flask --app wsgi db migrate -m "Describe model changes"
```

Review the generated migration, then apply it:

```bash
flask --app wsgi db upgrade
```

### Docker Compose

Apply existing migrations to PostgreSQL:

```bash
docker compose exec web flask --app wsgi db upgrade
```

Inspect the current migration revision:

```bash
docker compose exec web flask --app wsgi db current
```

Existing migrations initialize the database schema without
automatically transferring records between database engines.

## Security

- Passwords are hashed before storage.
- JWT signatures and expiration are verified on protected routes.
- Role-based access is enforced for administrative endpoints.
- Project ownership is enforced on protected resources.
- Secrets are supplied through environment variables at runtime.
- Local environment files are excluded from version control
  and Docker builds.
- PostgreSQL is accessed through the internal Docker network.
- The Docker Compose web port is bound to localhost.

## License

Copyright © 2026 Ashlyn Williams.

This project is licensed under the PolyForm Noncommercial License 1.0.0.

Personal, educational, and other permitted noncommercial use is free.
Commercial use, resale, and for-profit distribution require separate
written permission from the copyright holder, except where expressly
permitted by the license.

See [LICENSE](LICENSE) for the complete terms.

User-uploaded projects and externally linked repositories retain their
respective ownership and licensing terms.
