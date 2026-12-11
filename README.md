# Project Manager API

A Flask REST API designed to help software engineering students organize
their development projects and track their progress. Users will be able
to create, view, update, and delete their own projects.

This project is currently under active development as part of the
BE106 Backend Project course.

## Project Structure

```text
project-manager-api/
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── extensions.py
│   ├── models.py
│   ├── auth/
│   │   ├── __init__.py
│   │   └── routes.py
│   └── main/
│       ├── __init__.py
│       └── routes.py
├── migrations/
├── .env.example
├── .gitignore
├── LICENSE
├── README.md
├── requirements.txt
└── wsgi.py
```

- `app/__init__.py` — Application factory and blueprint registration.
- `app/config.py` — Development, testing, and production configuration.
- `app/extensions.py` — SQLAlchemy and Flask-Migrate extension instances.
- `app/models.py` — Database models.
- `app/auth/` — Authentication-related routes.
- `app/main/` — General application routes and health checks.
- `migrations/` — Database schema migration history.
- `wsgi.py` — Application entry point.

## Setup

### Prerequisites

- Python 3.14.8
- Git

### Installation

Clone the repository:

```bash
git clone -b feature/unit-2-auth https://github.com/ashlynwilliams1206/project-manager-api.git
cd project-manager-api
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

### Environment Variables

Create the local environment configuration from the provided template:

```bash
cp .env.example .env
```

Replace the placeholders in `.env` with the appropriate values.

| Variable | Description |
|----------|-------------|
| `JWT_SECRET` | Secret key used for JWT authentication. |
| `DATABASE_URL` | Database connection URI. |

For local development, `DATABASE_URL` can be set to
`sqlite:///dev.db`. If omitted, development uses this database
by default.

Testing and production require an explicit database URI.
`JWT_SECRET` is required in all three environments.

Keep `.env` local. It is excluded from version control, while
`.env.example` is tracked as a configuration template.

### Database Initialization

This project uses SQLAlchemy for database models and Flask-Migrate
for database schema management.

The initial migration is included in the repository. Apply the
existing migrations to initialize the database:

```bash
flask --app wsgi db upgrade
```

### Running the Application

Start the Flask development server:

```bash
flask --app wsgi run
```

The API is available locally at:

http://127.0.0.1:5000

Verify that the application is running:

```bash
curl http://127.0.0.1:5000/health
```

Expected response:

```json
{
  "status": "ok"
}
```

## API Endpoints

The following endpoints are currently implemented:

| Method | Endpoint | Description | Success Status |
|--------|----------|-------------|----------------|
| GET | `/health` | Check API availability | 200 |
| GET | `/main/ping` | Verify application connectivity | 200 |
| POST | `/users` | Register a new user | 201 |

## Database Migrations

When making changes to database models, generate a new migration:

```bash
flask --app wsgi db migrate -m "Describe model changes"
```

Review the generated migration, then apply it:

```bash
flask --app wsgi db upgrade
```

Migration scripts are tracked in version control to maintain a
consistent database schema across environments.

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
