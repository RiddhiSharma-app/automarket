# AutoMarket API

Backend for the AutoMarket used-car marketplace. Dealers list cars, buyers
search and send enquiries (leads), and users can watch a car and get an email
when its price drops.

## Stack

- Python 3.8+
- FastAPI
- PostgreSQL
- Redis + RQ for background jobs

## Getting started

```bash
cp .env.example .env
docker-compose up --build
```

The API will be available at http://localhost:8000 and the interactive docs at
http://localhost:8000/docs.

Migrations run automatically when the `api` container starts. To run them by hand:

```bash
docker-compose exec api alembic upgrade head
```

### Seed data

```bash
docker-compose exec api python scripts/seed.py
```

This loads a full-size dataset (dealers, listings, price history, leads) and
takes a while. Use `--scale 0.01` for a small dataset. All seeded users have
the password `password123`; the admin login is `admin@automarket.co.uk`.

### Creating an admin user

```bash
docker-compose exec api python scripts/create_admin.py --email you@automarket.co.uk
```

## Running tests

Tests need a Postgres database. With docker-compose running:

```bash
docker-compose exec api pytest
```

Locally, set `TEST_DATABASE_URL` to point at an empty database.

## Main endpoints

| Method | Path                          | Notes                        |
|--------|-------------------------------|------------------------------|
| POST   | /api/auth/token               | OAuth2 password login        |
| GET    | /api/listings/{id}            |                              |
| POST   | /api/listings                 | dealer only                  |
| GET    | /api/search                   | make, model, price, year...  |
| POST   | /api/leads                    | send an enquiry to a dealer  |
| GET    | /api/dealers/{id}/stats       | dealer dashboard             |
| POST   | /api/alerts                   | watch a listing              |

## Background jobs

The `worker` service runs an RQ worker. The price alert check runs every 15
minutes and emails users when a watched car drops in price. Emails are sent via
SendGrid in production (`SENDGRID_API_KEY`).

## Deployment

CI runs on Azure Pipelines (`azure-pipelines.yml`). Merges to `main` are
deployed to the staging App Service automatically.
