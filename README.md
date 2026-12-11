
# Project Manager API

A Flask REST API designed to help software engineering students organize
their development projects and track their progress. Users will be able
to create, view, update, and delete their own projects.

## Setup

Requires Python 3.14.8 and Git.

Clone the repository:

```bash
git clone https://github.com/ashlynwilliams1206/project-manager-api.git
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

Set up the environment variables below, then start the app:

```bash
flask --app wsgi run
```

## Environment Variables

Copy the provided template:

```bash
cp .env.example .env
```

Replace the placeholders with your own values.

| Variable | Description |
|----------|-------------|
| JWT_SECRET | Secret key used for JWT authentication. |
| DATABASE_URL | Database connection URI. |

For local development, DATABASE_URL can be set to `sqlite:///dev.db`.
If omitted, development uses this database by default.

Testing and production require an explicit database URI.
JWT_SECRET is required in all three environments.

Keep `.env` local. It is excluded from version control, while
`.env.example` is tracked as a configuration template.

## Migrations

This project uses Flask-Migrate to manage database schema changes.

After migrations have been initialized, generate a migration whenever
the models change:

```bash
flask --app wsgi db migrate -m "Describe model changes"
```

Apply pending migrations:

```bash
flask --app wsgi db upgrade
```

Migrations have not been initialized yet and are not required to run
the current application.

## License

Copyright © 2026 Ashlyn Williams.

This project is licensed under the PolyForm Noncommercial License 1.0.0.

Personal, educational, and other permitted noncommercial use is free. Commercial use, resale, and for-profit distribution require separate written permission from the copyright holder, except where expressly permitted by the license.

See [LICENSE](LICENSE) for the complete terms.

User-uploaded projects and externally linked repositories retain their respective ownership and licensing terms.
