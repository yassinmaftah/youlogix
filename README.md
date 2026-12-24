# YouLogiX — Integrated Logistics Management Platform

YouLogiX is an AI-powered logistics management backend designed for YouExpress, a Moroccan logistics company.

The platform centralizes parcel management, delivery operations, customer information, geographic zones and shipment status tracking. It also integrates a fine-tuned Large Language Model (LLM) to provide intelligent customer support.

Developed as part of the YouCode Artificial Intelligence training program.

## Features

### Logistics Management

- Sender and recipient management.
- Delivery driver management.
- Geographic delivery zone management.
- Parcel creation, modification and tracking.
- Driver assignment.
- Parcel lifecycle management.
- Automatic shipment status history.
- Parcel priority management.
- Search, filtering, sorting and pagination.
- Soft deletion of parcels.

### AI Customer Support

- Integration with a fine-tuned Qwen2.5-1.5B-Instruct model.
- LoRA-based fine-tuning for customer support.
- Remote model inference using vLLM.
- Asynchronous communication through HTTPX.
- Conversation history support.
- Configurable request timeout.
- Centralized external service error handling.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| FastAPI | REST API framework |
| PostgreSQL 16 | Relational database |
| SQLAlchemy 2 | Object-relational mapping |
| Pydantic 2 | Data validation and serialization |
| Pydantic Settings | Environment configuration |
| Alembic | Database migrations |
| Docker & Docker Compose | Containerization |
| HTTPX | Asynchronous HTTP communication |
| Qwen2.5-1.5B-Instruct | Language model |
| LoRA | Parameter-efficient fine-tuning |
| vLLM | Model inference server |
| Vast.ai | Remote GPU infrastructure |
| Swagger UI | Interactive API documentation |
| Git & GitHub | Version control |
| Jira | Project management |

## Software Architecture

YouLogiX follows a feature-based modular monolith architecture inspired by Clean Architecture principles.

Each business module separates HTTP request handling, business logic, database access and data transformation.

```mermaid
flowchart TD
    A[Client / Swagger UI] --> B[FastAPI Routers]
    B --> C[Business Services]
    C --> D[Repositories]
    D --> E[(PostgreSQL)]
    C --> F[HTTPX LLM Client]
    F --> G[SSH Tunnel]
    G --> H[vLLM Inference Server]
    H --> I[Qwen2.5 + LoRA]
```

### Layer Responsibilities

| Layer | Responsibility |
|---|---|
| Router | HTTP endpoints and request handling |
| Schema | Request and response validation |
| Service | Business logic and transaction management |
| Repository | Database queries and persistence |
| Mapper | Transformation between data representations |
| Model | SQLAlchemy database entities |
| Dependencies | FastAPI dependency injection |
| Client | Communication with external services |

Centralized exception handling provides consistent HTTP error responses across the application.

## Project Structure

```text
youlogix/
├── alembic/
│   ├── versions/
│   └── env.py
├── app/
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── exceptions.py
│   │   ├── handlers.py
│   │   └── models.py
│   ├── modules/
│   │   ├── senders/
│   │   ├── recipients/
│   │   ├── zones/
│   │   ├── drivers/
│   │   ├── parcels/
│   │   └── chatbot/
│   ├── shared/
│   │   └── pagination.py
│   └── main.py
├── docs/
│   ├── class-diagram.puml
│   └── class-diagram.png
├── tests/
├── .env.example
├── .gitignore
├── alembic.ini
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

## UML Class Diagram

The domain model contains six main entities:

- Sender
- Recipient
- Zone
- Driver
- Parcel
- StatusHistory

Part 2 adds User and UserRole. The parcel enumerations are ParcelStatus and ParcelPriority.

The original Part 1 diagram image is retained in the repository. The updated Part 2 diagram is in the editable PlantUML source below.

The editable PlantUML source is available in `docs/class-diagram.puml`.

## Parcel Lifecycle

```mermaid
stateDiagram-v2
    [*] --> CREATED
    CREATED --> COLLECTED
    COLLECTED --> IN_STOCK
    IN_STOCK --> IN_TRANSIT
    IN_TRANSIT --> DELIVERED
    DELIVERED --> [*]
```

### Parcel Statuses

| Status | Description |
|---|---|
| CREATED | Parcel registered in the system |
| COLLECTED | Parcel collected |
| IN_STOCK | Parcel stored at a logistics facility |
| IN_TRANSIT | Parcel being transported |
| DELIVERED | Parcel delivered to its recipient |

### Parcel Priorities

- LOW
- NORMAL
- HIGH

### Business Rules

- Parcel weight must be greater than zero.
- Each parcel must have a valid sender, recipient and delivery zone.
- Driver assignment is optional during parcel creation.
- Sender email addresses must be unique.
- Parcel creation automatically generates an initial status history record.
- Parcel status changes generate additional history records.
- Parcel deletion is handled through soft deletion to preserve historical information.

## Installation and Setup

### Prerequisites

- Git
- Docker
- Docker Compose
- An accessible LLM inference server for chatbot functionality

### 1. Clone the repository

```bash
git clone https://github.com/yassinmaftah/youlogix.git
cd youlogix
```

### 2. Configure environment variables

On Linux or macOS:

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Update the environment variables according to your local configuration.

### 3. Start the application

```bash
docker compose up --build -d
```

### 4. Apply database migrations

```bash
docker compose exec api alembic upgrade head
```

### 5. Verify the containers

```bash
docker compose ps
```

### 6. Access the application

| Resource | URL |
|---|---|
| API | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| OpenAPI specification | http://localhost:8000/openapi.json |
| Application health | http://localhost:8000/health |
| Database health | http://localhost:8000/health/db |

## Environment Variables

| Variable | Description |
|---|---|
| APP_NAME | Application name |
| POSTGRES_DB | PostgreSQL database name |
| POSTGRES_USER | PostgreSQL username |
| POSTGRES_PASSWORD | PostgreSQL password |
| DATABASE_URL | SQLAlchemy database connection URL |
| LLM_API_URL | Complete LLM chat completions endpoint |
| LLM_MODEL | Model identifier exposed by vLLM |
| LLM_API_KEY | Optional inference API authentication key |
| LLM_TIMEOUT | HTTPX timeout in seconds |

Example LLM configuration:

```env
LLM_API_URL=http://host.docker.internal:18000/v1/chat/completions
LLM_MODEL=customer-support-lora
LLM_API_KEY=
LLM_TIMEOUT=60
```

The `.env` file must not be committed to version control. The credentials in `.env.example` are intended for local development only.

## Database Migrations

Apply all available migrations:

```bash
docker compose exec api alembic upgrade head
```

Check the current database revision:

```bash
docker compose exec api alembic current
```

Check for differences between SQLAlchemy models and migrations:

```bash
docker compose exec api alembic check
```

Create a new migration after modifying database models:

```bash
docker compose exec api alembic revision --autogenerate -m "describe changes"
```

## API Documentation

The application exposes logistics, authentication, public tracking, chatbot and health endpoints.

### Standard CRUD Endpoints

The following operations are available for senders, recipients, zones, drivers and parcels.

| Method | Endpoint | Description |
|---|---|---|
| POST | /api/v1/{resource} | Create a resource |
| GET | /api/v1/{resource} | List resources |
| GET | /api/v1/{resource}/{id} | Retrieve a resource |
| PUT | /api/v1/{resource}/{id} | Update a resource |
| DELETE | /api/v1/{resource}/{id} | Delete a resource |

Available resources:

- `senders`
- `recipients`
- `zones`
- `drivers`
- `parcels`

### Parcel Operations

| Method | Endpoint | Description |
|---|---|---|
| PATCH | /api/v1/parcels/{parcel_id}/assign | Assign a driver |
| PATCH | /api/v1/parcels/{parcel_id}/status | Update parcel status |
| GET | /api/v1/parcels/{parcel_id}/history | Retrieve status history |

### Chatbot

| Method | Endpoint | Description |
|---|---|---|
| POST | /api/v1/chatbot/chat | Generate a customer support response |

### Health Checks

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Application root |
| GET | /health | Application health |
| GET | /health/db | Database connectivity |

The complete request schemas, response schemas and supported query parameters are available through Swagger UI.

## AI Chatbot Integration

The chatbot integrates a customer support language model developed in a separate fine-tuning project.

**Model details**

| Property | Value |
|---|---|
| Base model | Qwen/Qwen2.5-1.5B-Instruct |
| Fine-tuning method | LoRA |
| Training dataset | Bitext Customer Support |
| Inference engine | vLLM |
| Deployment platform | Vast.ai |
| GPU used | NVIDIA RTX 3090 |
| Model alias | customer-support-lora |
| Temperature | 0.3 |
| Maximum generated tokens | 256 |

Fine-tuning project:

https://github.com/yassinmaftah/customer-support-llm

### Inference Architecture

```mermaid
sequenceDiagram
    participant U as User
    participant A as FastAPI
    participant S as Chatbot Service
    participant H as HTTPX Client
    participant V as Remote vLLM

    U->>A: POST /api/v1/chatbot/chat
    A->>S: Validate request
    S->>H: Build conversation messages
    H->>V: POST /v1/chat/completions
    V-->>H: Generated response
    H-->>S: Inference result
    S-->>A: Mapped response
    A-->>U: JSON response
```

### Connecting to the Remote Model

The inference server runs remotely on a GPU instance. An SSH tunnel securely forwards requests from the local development environment to the remote vLLM server.

```bash
ssh -N -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -L 127.0.0.1:18000:127.0.0.1:18000 -p SSH_PORT root@GPU_HOST
```

Replace `SSH_PORT` and `GPU_HOST` with the values provided by your GPU instance.

Keep the SSH tunnel running while using the chatbot.

Verify model availability:

```bash
curl http://127.0.0.1:18000/v1/models
```

The logistics endpoints do not require an active inference server, provided the application environment is configured correctly.

### Example Chatbot Request

POST `/api/v1/chatbot/chat`

```json
{
  "message": "How can I track my package?",
  "history": []
}
```

Example response structure:

```json
{
  "response": "Generated customer support response",
  "model": "customer-support-lora"
}
```

Conversation history can be included in subsequent requests to provide additional context.

## Error Handling

The application uses centralized business exceptions and HTTP error handlers.

| HTTP Status | Description |
|---|---|
| 400 | Business rule violation |
| 404 | Resource not found |
| 409 | Resource conflict |
| 422 | Request validation error |
| 502 | External inference service failure |
| 504 | External inference service timeout |

Python logging is used to report external service failures and timeout errors.

## Testing and Validation

The application supports interactive manual testing through Swagger UI.

Validation performed during development includes:

- PostgreSQL connectivity.
- SQLAlchemy model configuration.
- Alembic migration execution.
- Remote model availability.
- Docker-to-inference-server connectivity.
- Chatbot response generation.
- French language support.
- Conversation history.
- Invalid request handling.
- External service failure handling (HTTP 502).
- Service recovery after reconnecting the SSH tunnel.
- External service timeout handling (HTTP 504).

Pytest is included as a development dependency.

## Known Limitations

- The chatbot does not directly access the logistics database.
- Generated responses may contain inaccurate or generic information.
- The chatbot cannot confirm real-time parcel locations or perform logistics operations.
- Chatbot availability depends on the external inference server.
- The current implementation is an educational backend prototype.
- Authentication and role-based access control are implemented; production deployment still requires HTTPS and operational hardening.
- Additional automated testing and model evaluation are recommended.

## Future Improvements

- Database-connected AI tools for real-time parcel tracking.
- Retrieval-Augmented Generation for company-specific support.
- Automated notifications for shipment status changes.
- Expanded unit and integration test coverage.
- CI/CD pipelines.
- Production monitoring and observability.

## Author

**Yassine Maftah**

AI Developer — YouCode

GitHub: https://github.com/yassinmaftah

Developed as an educational project for logistics management and applied artificial intelligence.

## Part 2 — Authentication and authorization

Generate a local JWT secret with `python3 -c 'import secrets; print(secrets.token_hex(32))'`
and set it as `JWT_SECRET_KEY` in the untracked `.env` file. Keep HS256 and a
short access token lifetime (default 30 minutes). Never publish tokens or secrets.

After `docker compose up --build -d`, apply migrations with
`docker compose exec api alembic upgrade head`.
Create a manager interactively (only if no manager exists):

```bash
docker compose exec api python -m scripts.create_manager
```

- `POST /auth/register`: public sender registration.
- `POST /auth/login`: JSON email/password, returns a bearer access token.
- `GET /auth/me`: authenticated profile.
- `POST /auth/drivers`: manager creates a login for an existing driver.
- Manager: all logistics operations.
- Driver: own assigned parcels and status updates.
- Sender: create parcels for their linked profile and view their own parcels.
- `GET /public/colis/{id}/statut`: public tracking, only status,
  last status change timestamp and destination city.
- `POST /api/v1/chatbot/chat`: public support chatbot.
- Other API routes require authentication; database health is manager-only.
  Swagger and the dashboard shell remain accessible for documentation/login.

Use `Authorization: Bearer <access_token>`. Missing or invalid credentials
return 401; insufficient roles or ownership return 403.
The dashboard stores the token only in memory; refresh requires login again.
For sender parcel creation, use the recipient and zone IDs supplied by the
logistics manager.

## Part 2 — Automated verification

Run the entire suite once, without Swagger:

```bash
bash scripts/test_all.sh
```

The suite starts a separate PostgreSQL 16 database in a dedicated Compose
project and runs Alembic migrations. Development records are not used or
modified. The isolated test database is discarded after the run.

Unit tests cover Argon2, JWT claims/signatures/expiration, mocked parcel
services, transition rules and mappers. Integration tests cover authentication,
role and ownership checks, CRUD, shipment lifecycle, filtering/pagination,
public tracking and chatbot routing (the remote model is mocked).

The suite fails if service-layer line coverage is below 80%.
Generated reports:

- `reports/coverage-terminal.txt`
- `reports/htmlcov/index.html`
- `reports/coverage.xml`

Include the actual generated reports with the submission. The tests do not
verify live availability of the remote LLM; that requires the configured
model server or SSH tunnel.
