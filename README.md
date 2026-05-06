# CollabHub

A platform where college engineers, new grads, and developers can post project ideas, discover projects, join teams, and build real-world experience together.

## Features

- **Authentication** — Register, login, JWT-based sessions with secure refresh token rotation
- **User Profiles** — Bio, school, skills (predefined + custom), profile picture upload, social links
- **Project Creation** — Multi-step wizard to define project details, tech stack, and open roles/tasks
- **Browse & Search** — Filter projects by skills, status, and keywords with paginated results
- **Join Requests** — Request to join projects, owners approve/reject applicants
- **Bookmarks** — Save interesting projects for later
- **Dashboard** — View owned, joined, and bookmarked projects in one place
- **Notifications** — In-app notifications for join requests, approvals, and team changes

## Tech Stack

### Backend
- **Python 3** with **FastAPI 0.115**
- **Uvicorn** — ASGI server
- **SQLAlchemy 2.0** — Async ORM with MySQL (via `aiomysql`)
- **Alembic** — Database migration management
- **python-jose** — JWT token generation and validation
- **passlib / BCrypt** — Password hashing
- **pydantic-settings** — Environment-based configuration
- **slowapi** — Rate limiting

### Frontend
- **Next.js 16** (App Router) with **TypeScript**
- **React 19** with **Tailwind CSS 4**
- **shadcn/ui** — UI component library (Radix primitives)
- **TanStack Query** — Server state management
- **React Hook Form** + **Zod 4** — Form handling and validation
- **Axios** — HTTP client with interceptors for auth
- **Lucide React** — Icons

### Infrastructure
- **MySQL 8.0** via Docker Compose
- **Flyway** migrations for schema versioning

## Project Structure



## Getting Started

### Prerequisites

- **Python 3.11+**
- **Node.js** 18+
- **Docker** & **Docker Compose**

### 1. Start the Database

```bash
docker-compose up -d
```

This starts MySQL 8.0 on **port 3307** (to avoid conflicts with a local MySQL instance on 3306).

### 2. Start the Backend

```bash
cd python_backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

The API starts at `http://localhost:8000/api/v1`. Alembic automatically applies migrations before startup.

### 3. Start the Frontend

```bash
cd frontend
npm install
npm run dev
```

The app starts at `http://localhost:3000`.

## API Overview

All endpoints are prefixed with `/api/v1` (`http://localhost:8000`). Authenticated endpoints require `Authorization: Bearer <token>`.

| Area | Endpoints |
|------|-----------|
| **Auth** | `POST /auth/register`, `/auth/login`, `/auth/refresh`, `/auth/logout` |
| **Users** | `GET /users/me`, `PUT /users/me`, `PUT /users/me/skills`, `POST /users/me/profile-pic`, `GET /users/{id}` |
| **Projects** | `POST /projects`, `GET /projects`, `GET /projects/{id}`, `PUT /projects/{id}`, `DELETE /projects/{id}` |
| **Members** | `GET /projects/{id}/members`, `POST /projects/{id}/join-requests`, `PUT /projects/{id}/join-requests/{reqId}` |
| **Bookmarks** | `POST /projects/{id}/interest`, `DELETE /projects/{id}/interest` |
| **Notifications** | `GET /notifications`, `GET /notifications/unread-count`, `PUT /notifications/{id}/read` |
| **Skills** | `GET /skills` |

All responses use a uniform envelope:

```json
{
  "status": "success",
  "data": { ... },
  "message": "Optional message",
  "timestamp": "2025-01-01T00:00:00Z"
}
```

## Auth Strategy

- **Access token** — JWT (HS384), 15-minute expiry, stored in memory (not localStorage)
- **Refresh token** — 7-day expiry, `httpOnly` cookie, SHA-256 hashed in DB, rotated on every use
- **Password hashing** — BCrypt with strength 12
- **401 handling** — Axios interceptor automatically refreshes the token and retries the request

## Running Tests

```bash
# Backend
cd python_backend
pytest

# Frontend
cd frontend
npm test
```


## License

This project is licensed under the MIT License.