# Naitik Event Management API - Backend

## Setup

1.  **Environment Variables**: Ensure `.env` is populated with Supabase credentials.
2.  **Dependencies**: `pip install -r requirements.txt` (or use Docker).

## Database Migrations

The backend uses Alembic for database migrations.

### Running Migrations

To apply migrations to the Supabase database:

```bash
# If running locally with python installed
alembic upgrade head

# If using Docker
docker compose run backend alembic upgrade head
```

### Creating New Migrations

If you modify models, generate a new migration:

```bash
alembic revision --autogenerate -m "description of changes"
```

## Running the Server

```bash
uvicorn app.main:app --reload
```

## API Documentation

Once running, access:
-   Swagger UI: `http://localhost:8000/docs`
-   ReDoc: `http://localhost:8000/redoc`
