# Project Manager API

A Flask REST API designed to help software engineering students organize
their development projects and track their progress.

Users can register, authenticate, and create, view, update, and delete
their own projects. The API enforces resource ownership and role-based
access while providing consistent validation and error responses.

Developed as part of the BE106 Backend Project course.

**Live API:** [project-manager-api-c5yk.onrender.com](https://project-manager-api-c5yk.onrender.com)

**Live health check:** [/health](https://project-manager-api-c5yk.onrender.com/health)

The API returns JSON responses and can be tested using curl. To run the
application locally, follow the [Docker Compose instructions](#running-with-docker-compose).
To test the deployed application without installing anything beyond curl,
see [API Usage](#api-usage) and [Manual API Verification](#manual-api-verification).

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
│   ├── __init__.py          # Application factory and global error handling
│   ├── config.py            # Environment-specific configuration
│   ├── extensions.py        # SQLAlchemy and Flask-Migrate instances
│   ├── models.py            # User and Project models
│   ├── validation.py        # Shared request validation
│   ├── auth/
│   │   ├── __init__.py
│   │   ├── decorators.py    # JWT verification and route protection
│   │   └── routes.py        # Registration, login, profiles, admin access
│   └── main/
│       ├── __init__.py
│       ├── health.py        # Health and connectivity endpoints
│       └── routes.py        # Project CRUD, ownership, and pagination
├── docs/
│   └── CRUD_WALKTHROUGH.md
├── migrations/              # Database schema migration history
├── .dockerignore            # Docker build exclusions
├── .env.example             # Environment configuration template
├── .gitignore               # Version control exclusions
├── Dockerfile               # Application image and Gunicorn startup
├── docker-compose.yml       # Application and PostgreSQL services
├── LICENSE
├── README.md
├── requirements.txt         # Pinned Python dependencies
└── wsgi.py                  # Entry point and environment selection
```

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

The application supports two local execution environments:

- Docker Compose with PostgreSQL
- Local Python virtual environment with SQLite

Docker Compose is the recommended setup method.

### Clone the Repository

```bash
git clone https://github.com/ashlynwilliams1206/project-manager-api.git
cd project-manager-api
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

Run the command twice and use a different generated value for each of
`JWT_SECRET` and `POSTGRES_PASSWORD` in `.env`. Keep the example
PostgreSQL username and database name unless you need to change them.
Hexadecimal passwords avoid reserved characters in the database URI.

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

`JWT_SECRET` is required in all three environments. `JWT_LIFETIME_SECONDS`
must be a positive integer.

For Docker Compose, leave `APP_ENV` unset or set it to `production`, and
leave `PORT` unset or set it to `5000` to match the container port mapping.
For the local Flask development server, use `development`.

Keep `.env` local. It is excluded from version control and Docker
builds, while `.env.example` is tracked as a configuration template.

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

Complete the [repository setup](#clone-the-repository) and
[environment configuration](#environment-configuration) before starting
the containers.

Ensure `.env` contains separate, securely generated values for
`JWT_SECRET` and `POSTGRES_PASSWORD`.

With Docker running, execute the following from the project root:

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

Existing database migrations are applied automatically when the web
container starts, before Gunicorn begins serving requests. No additional
migration command is required for a fresh Docker Compose installation.
If migrations fail, Gunicorn does not start; inspect the web service logs.

After the web service has started, verify the current migration revision:

```bash
docker compose exec web flask --app wsgi db current
docker compose exec web flask --app wsgi db heads
```

The current revision should match the head revision.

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

The health endpoint confirms that the application is responding. It does
not independently verify database connectivity. Use the migration commands
and database-backed API requests to verify database initialization.
If the web service is still starting, check `docker compose ps` and
`docker compose logs --tail=30 web db` before retrying.

### Stop and Restart

Stop and remove the containers:

```bash
docker compose down
```

Restart the services:

```bash
docker compose up -d
```

PostgreSQL data is persisted through the `postgres_data` named volume.
Removing and recreating the containers does not remove stored
users or projects.

Do not use `docker compose down -v` unless you intend to delete
the database volume and its stored data.

## Local Development

### Prerequisites

- Python 3.14 (developed with 3.14.8)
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

Ensure `.env` has been created and contains a valid `JWT_SECRET`
and `DATABASE_URL=sqlite:///dev.db`. For local development, do not use
the container-only database hostname `db`.

Select the development configuration in your shell:

```bash
export APP_ENV=development
```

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

## Deployment

The application is hosted on [Render](https://render.com/) using the project's Dockerfile, with a managed PostgreSQL database hosted on [Neon](https://neon.com/).

The application and database are hosted independently, allowing database records to persist across application restarts and redeployments. Gunicorn listens on the port assigned by Render, and existing database migrations run automatically before the server starts.

The hosted environment uses production configuration, a PostgreSQL `DATABASE_URL` compatible with the Psycopg driver, `JWT_SECRET`, and `JWT_LIFETIME_SECONDS` (optional, defaults to 3600). Production credentials are configured through Render's environment variables and are not committed to Git.

### Database Environments

| Environment | Database | Storage |
|---|---|---|
| Local Flask development | SQLite | Local database file |
| Docker Compose | PostgreSQL 16 | Persistent Docker volume |
| Production (Render) | Neon PostgreSQL | Managed cloud database |

Neon is used for the current hosted deployment. Developers running the application locally do not need a Neon or Render account.

### Verify the Deployed Application

```bash
curl -i https://project-manager-api-c5yk.onrender.com/health
```

Expected status: `200 OK`, with `{"status":"ok"}`.

## API Usage

Choose the base URL for the environment you want to test:

| Environment | Base URL |
|-------------|----------|
| Docker Compose | `http://127.0.0.1:5001` |
| Local Flask development | `http://127.0.0.1:5000` |
| Live deployment | `https://project-manager-api-c5yk.onrender.com` |

The examples below use a Bash or Zsh shell and curl. Set `BASE_URL` once
before making requests:

```bash
BASE_URL="http://127.0.0.1:5001"
```

To test the hosted API instead:

```bash
BASE_URL="https://project-manager-api-c5yk.onrender.com"
```

Use disposable test accounts and projects, especially on the hosted API.
The examples do not require an administrative account.

### Register a User

```bash
curl -i -X POST "$BASE_URL/users" \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"ExamplePass123!"}'
```

Expected status: 201 Created.

Use a different email if the example account already exists, and use
the same email and password for the login request.

### Log In

```bash
curl -i -X POST "$BASE_URL/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"ExamplePass123!"}'
```

Expected status: 200 OK.

The response contains a `token` field. Copy its value (without JSON
quotation marks) into a local shell variable:

```bash
TOKEN="your_jwt_here"
```

### Create a Project

```bash
curl -i -X POST "$BASE_URL/projects" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Example Project",
    "description": "Test project creation",
    "priority": "high",
    "status": "in_progress"
  }'
```

Expected status: 201 Created. The response includes the project `id` and
its owning `user_id`. Assign the actual returned project ID to a shell
variable before continuing (the value below is only an example):

```bash
PROJECT_ID=1
```

The client must not supply `user_id`; the API assigns ownership using
the authenticated user's identity.

### List Projects

```bash
curl -i "$BASE_URL/projects" \
  -H "Authorization: Bearer $TOKEN"
```

Expected status: 200 OK.

### Retrieve a Project

```bash
curl -i "$BASE_URL/projects/$PROJECT_ID" \
  -H "Authorization: Bearer $TOKEN"
```

Expected status: 200 OK.

### Update a Project

```bash
curl -i -X PATCH "$BASE_URL/projects/$PROJECT_ID" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"status":"completed"}'
```

Expected status: 200 OK.

### Delete a Project

```bash
curl -i -X DELETE "$BASE_URL/projects/$PROJECT_ID" \
  -H "Authorization: Bearer $TOKEN"
```

Expected status: 204 No Content. Retrieving the same project afterward
returns 404 Not Found. If you are also testing ownership, perform the
cross-user requests below before deleting the project.

## Pagination

The project collection endpoint supports pagination using the following query parameters:

| Parameter | Default | Accepted Values |
|-----------|---------|-----------------|
| page | 1 | Integers greater than or equal to 1 |
| per_page | 10 | Integers from 1 to 50 |

Example:

```bash
curl -i "$BASE_URL/projects?page=1&per_page=5" \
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

## Manual API Verification

The following checks can be performed against either the local Docker Compose API or the live deployment. Select the desired `BASE_URL` from [API Usage](#api-usage).

### Verify Registration, Login, and Ownership

1. Check `GET /health` for HTTP 200.
2. Register User A and log in using the examples above. Save the returned

   JWT in `TOKEN`.
3. Create a project as User A and set `PROJECT_ID` to the returned ID.
4. Retrieve the project using User A's token and confirm that its

   `user_id` matches User A's registered ID.
5. Register and log in as a different user (User B):

```bash
curl -i -X POST "$BASE_URL/users" \
  -H "Content-Type: application/json" \
  -d '{"email":"review-user-b@example.com","password":"ExamplePass456!"}'

curl -i -X POST "$BASE_URL/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"review-user-b@example.com","password":"ExamplePass456!"}'
```

Use a new email if needed. Copy User B's returned token into a separate
shell variable, preserving User A's token:

```bash
TOKEN_B="user_b_jwt_here"
```

Try to retrieve, update, and delete User A's project as User B:

```bash
curl -i "$BASE_URL/projects/$PROJECT_ID" \
  -H "Authorization: Bearer $TOKEN_B"

curl -i -X PATCH "$BASE_URL/projects/$PROJECT_ID" \
  -H "Authorization: Bearer $TOKEN_B" \
  -H "Content-Type: application/json" \
  -d '{"status":"completed"}'

curl -i -X DELETE "$BASE_URL/projects/$PROJECT_ID" \
  -H "Authorization: Bearer $TOKEN_B"
```

Each request should return 403 Forbidden with the following JSON:

```json
{
  "code": "forbidden",
  "message": "Access forbidden",
  "details": {}
}
```

`get_owned_project()` in `app/main/routes.py` loads the project by ID
and compares its `user_id` with `g.current_user_id`, which is set by
`token_required` in `app/auth/decorators.py` after JWT verification.
The ownership check rejects a mismatched ID with HTTP 403.

Finally, retrieve the project again with User A's token to confirm it
still exists, then use User A's token to update and delete it. The API
currently does not provide an account deletion endpoint, so the disposable
user accounts remain in the database.

### Expected Results

| Request or scenario | Expected status |
|---------------------|-----------------|
| Health check | 200 |
| Registration with a new email | 201 |
| Duplicate registration | 409 |
| Valid login | 200 |
| Invalid login | 401 |
| Protected request without a token | 401 |
| Protected request with an expired or invalid token | 401 |
| Create an owned project | 201 |
| List or retrieve owned projects | 200 |
| Update an owned project | 200 |
| Cross-user GET, PATCH, or DELETE | 403 |
| Regular user requesting `/admin/status` | 403 |
| Invalid project data or pagination parameters | 400 |
| Delete an owned project | 204 |
| Retrieve a deleted project | 404 |

These are manual verification instructions and expected responses, not
recorded test results. Redact real credentials and JWTs from shared
terminal output.

## Database Migrations

Database models are defined using SQLAlchemy, and schema changes are
managed through Flask-Migrate and Alembic. Migration scripts are tracked
in version control to maintain a consistent database schema across
environments.

Existing migrations are applied automatically during Docker container
startup. For initial database setup and migration verification, follow
the instructions for [Docker Compose](#running-with-docker-compose)
or [Local Development](#local-development).

### Creating a Migration

After modifying database models, generate a migration using the local
development environment:

```bash
flask --app wsgi db migrate -m "Describe model changes"
```

Review the generated migration before applying it:

```bash
flask --app wsgi db upgrade
```

### Applying Changes with Docker Compose

After adding and reviewing a migration, rebuild and restart the
services to apply it:

```bash
docker compose up --build -d
```

For manual maintenance on an already running container:

```bash
docker compose exec web flask --app wsgi db upgrade
```

Migration scripts manage the database schema without automatically
transferring records between database engines.

## Security

- **Authentication and authorization:** Password hashing, JWT signature and expiration verification, role-based access, and resource ownership enforcement. See [Authentication](#authentication).
- **Secrets management:** Credentials are supplied through environment variables. Local environment files are excluded from version control and Docker builds.
- **Network isolation:** Docker Compose accesses PostgreSQL through its internal network without publishing a database port. The Docker Compose web service is bound to localhost.
- **Request handling:** Incoming data is validated, and errors are returned using a consistent JSON structure. Clients cannot assign or modify project ownership directly.
- **Production transport:** The hosted API is accessible through HTTPS.

Use disposable accounts when testing the hosted API, and redact credentials and authentication tokens from shared terminal output.

## Future Development & Project Vision

While the current implementation focuses on authenticated project management and resource ownership, the application is designed to evolve into a lightweight software project intelligence and development lifecycle management platform.

The long-term objective is to bridge the gap between manually tracking development projects and understanding their actual implementation, structure, progress, and readiness.

### Account Management and Developer Experience

- Secure account deletion and associated resource cleanup.
- Automated unit, integration, and API regression testing.
- Reusable HTTP verification tools for local and deployed environments.
- Interactive API documentation and browser-based endpoint testing.
- A dedicated web interface for project management and analysis.

### Project Import and Source Analysis

- Import existing software projects through ZIP archives and authorized Git repository integrations.
- Automatically detect programming languages, frameworks, dependencies, and application entry points.
- Generate structured project inventories and architectural summaries.
- Identify potentially sensitive files, missing configuration templates, and incomplete project documentation.
- Support secure, resource-limited inspection of project files without executing uploaded source code.

### Development History and Project Intelligence

- Maintain versioned project snapshots and development checkpoints.
- Compare project versions to identify structural changes, modified files, and implementation progress.
- Associate development requirements and acceptance criteria with supporting implementation evidence.
- Generate configurable project readiness, reproducibility, and deployment reports.
- Identify potential documentation drift, dependency changes, and unresolved development requirements.
- Produce portable project context and technical handoff packages for developers, reviewers, and AI-assisted development tools.

### AI-Assisted Development

- Generate context-aware project summaries and preliminary technical documentation.
- Provide source-grounded project analysis and development recommendations.
- Identify potential technical debt and opportunities for architectural improvement.
- Recommend relevant test cases based on detected application behavior and requirements.
- Support efficient context transfer between developers, projects, and AI coding assistants.

### Long-Term Direction

The application aims to provide an extensible, API-first foundation for managing not only software projects, but also the technical knowledge, development history, implementation evidence, and operational requirements associated with them.

Future capabilities may support educational project assessment, developer onboarding, technical handoffs, software readiness evaluations, and automated development workflows.

Development will prioritize modularity, security, portability, resource efficiency, and compatibility with existing development tools rather than attempting to replace them.

These capabilities represent potential future extensions and are not requirements for running or evaluating the current backend implementation.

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
