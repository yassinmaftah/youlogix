# YouLogiX

An AI-powered logistics management platform for YouExpress,
built as part of the YouCode AI training program.

## Technologies

- FastAPI
- PostgreSQL
- SQLAlchemy 2
- Pydantic 2
- Alembic
- Docker
- HTTPX
- vLLM

## Architecture

Feature-based modular monolith with a lightweight
Clean Architecture.

Router → Service → Repository → Database

## Installation

Copy .env.example to .env and configure the environment.

docker compose up --build -d

API documentation: http://localhost:8000/docs
