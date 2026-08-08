# TicketingMicroServicesFastAPI

The ticketing system is divided into four independent **FastAPI** services, each with its own **PostgreSQL** database, SQLAlchemy models, database.py file, and Alembic migrations (one database per service). Communication between services is exclusively via HTTP using HTTPX, with a shared JWT secret key for authentication and a shared X-Internal-Key header that protects internal connection points between services.

## 🚀 Key Features

- **Database per Service**: `UsersFA_DB`, `TicketsFA_DB`, `NotificationsFA_DB`, `AuditlogsFA_DB`.
- **JWT Auth & RBAC**: same `JWT_SECRET` and token payload (`id`, `email`, `role`) across all services; roles `Admin`, `Agent`, `Customer`.
- **Ticket Management**: full lifecycle (Open → In Progress → Resolved → Closed → Canceled) with assignment and status updates.
- **File Attachments**: 5 MB limit, stored on **Cloudinary** (Tickets service).
- **Audit Logging**: Tickets/Users fire audit events into the **AuditLogs** service over HTTP.
- **Email + In-app Notifications**: Tickets fires notification events into the **Notifications** service, which persists records and sends email via **Brevo**.
- **Internal endpoints**: `/api/internal/*` guarded by `X-Internal-Key` for service-to-service calls; user-facing `/api/*` routes keep JWT Bearer auth.
- **Per-service Swagger** at `http://localhost:<port>/api-docs`.
- **Bootstrap scripts**: `create_databases.py`, `run_migrations.py`, `start_services.py`.

## 🛠️ Tech Stack

- **Language**: Python 3.11+
- **Framework**: FastAPI
- **ORM**: SQLAlchemy 2.0 (async) with `asyncpg`
- **Validation**: Pydantic v2
- **Databases**: PostgreSQL (`UsersFA_DB`, `TicketsFA_DB`, `NotificationsFA_DB`, `AuditlogsFA_DB`)
- **Auth**: JWT (python-jose) + Passlib (bcrypt)
- **HTTP Client**: httpx (inter-service + Brevo email)
- **Migrations**: Alembic (one per service)
- **Storage**: Cloudinary (ticket attachments)
- **Email**: Brevo (Transactional API)

## 📂 Project Structure

```
TicketingMicroServicesFastAPI/
├── UsersMicroService/              # port 8001 · UsersFA_DB
│   ├── src/
│   │   ├── api/                    # routes, controllers, dependencies (auth + internal key)
│   │   ├── core/                   # config/settings.py, config/database.py, security/jwt.py, helpers/
│   │   ├── domain/                 # models/User, schemas, repositories, enums
│   │   ├── services/               # auth_service, user_service, seed_service
│   │   ├── clients/                # audit_logs_client (httpx → AuditLogs)
│   │   └── main.py
│   ├── alembic/                    # own migrations
│   ├── scripts/                    # create_db.py, seed_db.py
│   ├── .env
│   └── requirements.txt
├── TicketsMicroService/            # port 8002 · TicketsFA_DB
│   ├── src/
│   │   ├── api/
│   │   ├── core/
│   │   ├── domain/                 # models/Ticket, models/TicketAttachment
│   │   ├── services/               # ticket_service, cloudinary_service
│   │   ├── clients/                # users/notifications/audit_logs httpx clients
│   │   └── main.py
│   ├── alembic/
│   ├── scripts/
│   ├── .env
│   └── requirements.txt
├── NotificationsMicroService/      # port 8003 · NotificationsFA_DB
│   ├── src/
│   │   ├── api/
│   │   ├── core/
│   │   ├── domain/                 # models/Notification
│   │   ├── services/               # notification_service, email_service
│   │   ├── clients/                # email_client (Brevo httpx)
│   │   └── main.py
│   ├── alembic/
│   ├── scripts/
│   ├── .env
│   └── requirements.txt
├── AuditLogsMicroService/          # port 8004 · AuditlogsFA_DB
│   ├── src/
│   │   ├── api/
│   │   ├── core/
│   │   ├── domain/                 # models/AuditLog
│   │   ├── services/               # audit_log_service
│   │   └── main.py
│   ├── alembic/
│   ├── scripts/
│   ├── .env
│   └── requirements.txt
├── create_databases.py             # creates all 4 databases
├── run_migrations.py               # runs migrations (+ seeds users) on all services
├── start_services.py               # launches all services and opens their docs
└── README.md
```

Each service follows a layered architecture: **Routes → Controllers → Services → Repositories → Models**, with Pydantic v2 schemas and a per-service `database.py`.

## ⚙️ Setup & Installation

### Prerequisites

- Python 3.11+
- PostgreSQL running locally

### Installation

1. **Install dependencies** (repeat per service):
   ```bash
   cd UsersMicroService
   python -m venv .venv
   .venv\Scripts\activate      # Windows
   source .venv/bin/activate   # Linux/macOS
   pip install -r requirements.txt
   ```
   Or install from a single shared venv for all services.

2. **Configure environment variables** — each service has its own `.env` (copy from `.env.example`). Keep the **same** `JWT_SECRET` and `INTERNAL_API_KEY` across all services:
   ```env
   # UsersMicroService/.env
   DATABASE_URL=postgresql+asyncpg://postgres:root@localhost:5432/UsersFA_DB
   JWT_SECRET=super-secret-key-that-is-at-least-32-chars-long
   INTERNAL_API_KEY=ticketing-internal-key
   USERS_SERVICE_URL=http://localhost:8001
   TICKETS_SERVICE_URL=http://localhost:8002
   NOTIFICATIONS_SERVICE_URL=http://localhost:8003
   AUDIT_LOGS_SERVICE_URL=http://localhost:8004
   ```
   - `NotificationsMicroService/.env` additionally needs `BREVO_API_KEY`, `BREVO_SENDER_EMAIL`, `BREVO_SENDER_NAME`.
   - `TicketsMicroService/.env` additionally needs `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET`.

### Running the Application

```bash
# 1. Create all databases (UsersFA_DB, TicketsFA_DB, NotificationsFA_DB, AuditlogsFA_DB)
python create_databases.py

# 2. Run migrations and seed users
python run_migrations.py

# 3. Start all services (opens each /api-docs in the browser)
python start_services.py
```

Each service can also be run individually:

```bash
cd UsersMicroService
uvicorn src.main:app --reload --port 8001
```

| Service | Port | Database | Docs |
|---------|------|----------|------|
| UsersMicroService | 8001 | `UsersFA_DB` | http://localhost:8001/api-docs |
| TicketsMicroService | 8002 | `TicketsFA_DB` | http://localhost:8002/api-docs |
| NotificationsMicroService | 8003 | `NotificationsFA_DB` | http://localhost:8003/api-docs |
| AuditLogsMicroService | 8004 | `AuditlogsFA_DB` | http://localhost:8004/api-docs |

**Seed users** (UsersMicroService, password in parentheses):

| Username          | Email                       | Role     | Password |
|-------------------|-----------------------------|----------|----------|
| luism.desarrollo  | luism.desarrollo@gmail.com   | Admin    | `123456` |
| LuismDev          | morais.luism.dev@gmail.com   | Agent    | `123456` |
| LuisM             | morais.luism.net@gmail.com   | Customer | `12345678` |

## 🔐 Auth & Endpoints

All user-facing routes under `/api` (except `/auth/register` and `/auth/login`) require an `Authorization: Bearer <token>` header.

### UsersMicroService — port 8001

| Method | Path                    | Access              |
|--------|-------------------------|---------------------|
| POST   | `/api/auth/register`    | Public              |
| POST   | `/api/auth/login`       | Public              |
| GET    | `/api/users/me`         | Auth                |
| PUT    | `/api/users/me`         | Auth                |
| GET    | `/api/users`            | Agent / Admin       |
| GET    | `/api/users/{id}`       | Auth                |
| PUT    | `/api/users/{id}`       | Admin               |

### TicketsMicroService — port 8002

| Method | Path                                  | Access              |
|--------|---------------------------------------|---------------------|
| GET    | `/api/tickets`                        | Auth                |
| POST   | `/api/tickets`                        | Auth                |
| GET    | `/api/tickets/my`                     | Auth                |
| GET    | `/api/tickets/{id}`                   | Auth                |
| PUT    | `/api/tickets/{id}`                   | Auth                |
| DELETE | `/api/tickets/{id}`                   | Admin               |
| PATCH  | `/api/tickets/{id}/status`            | Agent / Admin       |
| POST   | `/api/tickets/{id}/assign`            | Agent / Admin       |
| GET    | `/api/tickets/{id}/attachments/{aid}` | Auth                |
| POST   | `/api/tickets/{id}/attachments`       | Auth (multipart `file`) |

### NotificationsMicroService — port 8003

| Method | Path                                  | Access |
|--------|---------------------------------------|--------|
| GET    | `/api/notifications/my`               | Auth   |
| GET    | `/api/notifications/all`               | Auth   |
| PATCH  | `/api/notifications/{id}/read`        | Auth   |

### AuditLogsMicroService — port 8004

| Method | Path                                | Access          |
|--------|-------------------------------------|------------------|
| GET    | `/api/audit-logs`                   | Agent / Admin    |
| GET    | `/api/audit-logs/{entity}/{record}` | Agent / Admin    |

### Hidden from Swagger (still functional)

- `GET` `/health` — per-service health check (reports DB connectivity).

## 🔄 Inter-Service Communication

Internal endpoints are mounted under `/api/internal/*` and require the `X-Internal-Key` header (value of `INTERNAL_API_KEY`). They are **hidden from the Swagger docs** (`include_in_schema=False`) and used only between services:

| Service         | Internal endpoint                               | Used by         |
|-----------------|--------------------------------------------------|-----------------|
| Users           | `GET /api/internal/users/{id}`                   | Tickets         |
| Users           | `POST /api/internal/users/batch` `{"ids": [...]}`| Tickets         |
| Users           | `GET /api/internal/users?role=Agent&is_active=true` | Tickets      |
| Notifications   | `POST /api/internal/notifications`               | Tickets         |
| AuditLogs       | `POST /api/internal/audit-logs`                  | Tickets, Users  |

**Orchestration flow** (TicketsMicroService):
- On **ticket create / update / status / assign / delete / attachment upload** → `POST /api/internal/audit-logs`.
- On **ticket create** → notify the creator and all active agents.
- On **ticket closed** → notify the creator.
- On **ticket assigned** → notify the creator.
- Notifications carry the full email payload so the Notifications service can send via Brevo and record `Sent` / `Failed` / `Logged` status.

Ticket read responses resolve creator/agent/uploader details live from the Users service (batch fetch), keeping a single source of truth for user data.

## 📖 API Documentation

Interactive Swagger documentation per service:
- Users: http://localhost:8001/api-docs
- Tickets: http://localhost:8002/api-docs
- Notifications: http://localhost:8003/api-docs
- AuditLogs: http://localhost:8004/api-docs

<kbd><img src="img/UsersMicroService.png" width="60%" height="90%" alt="UsersMicroService"></kbd>
<kbd><img src="img/TicketsMicroService.png" width="60%" height="90%" alt="TicketsMicroService"></kbd>
<kbd><img src="img/NotificationsMicroService.png" width="60%" height="90%" alt="NotificationsMicroService"></kbd>
<kbd><img src="img/AuditLogsMicroService.png" width="60%" height="90%" alt="AuditLogsMicroService"></kbd>

## 🗄️ Database Schemas

| Database             | Tables                                  |
|----------------------|-----------------------------------------|
| `UsersFA_DB`         | `users`                                 |
| `TicketsFA_DB`       | `tickets`, `ticket_attachments`         |
| `NotificationsFA_DB` | `notifications`                         |
| `AuditlogsFA_DB`     | `audit_logs`                            |

Cross-service foreign keys are intentionally removed (e.g. `tickets.creatorId`, `notifications.userId`, `ticket_attachments.uploaderId` are plain integers referencing rows in other services).

<kbd>
  <img src="img/UsersFA_DB.png" width="15%" alt="UsersFA_DB">
</kbd>
<kbd>
  <img src="img/TicketsFA_DB.png" width="40%" alt="TicketsFA_DB">
</kbd>
<kbd>
  <img src="img/NotificationsFA_DB.png" width="15%" alt="NotificationsFA_DB">
</kbd>
<kbd>
  <img src="img/AuditlogsFA_DB.png" width="15%" alt="AuditlogsFA_DB">
</kbd>
---

[DeepWiki moraisLuismNet/TicketingMicroServicesFastAPI](https://deepwiki.com/moraisLuismNet/TicketingMicroServicesFastAPI)
