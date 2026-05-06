# CollabHub — FastAPI Backend Plan

## What this is
A Python/FastAPI rewrite of the original Spring Boot backend. The Next.js frontend at `http://localhost:3000` requires **zero changes** — the FastAPI server exposes the exact same REST API on port 8080.

## Stack
| Concern | Tool |
|---------|------|
| Framework | FastAPI |
| ORM | SQLAlchemy 2.x (sync) |
| Database | MySQL 8.0 (same Docker Compose, port 3307) |
| Migrations | Alembic |
| JWT | python-jose (HS256) |
| Passwords | passlib/bcrypt (strength 12) |
| Validation | Pydantic v2 |
| Settings | pydantic-settings (.env file) |
| Rate limiting | slowapi |
| File uploads | FastAPI UploadFile + StaticFiles |
| FULLTEXT search | Raw SQL via SQLAlchemy text() |

## Auth strategy
- Access token: JWT HS256, 15-minute expiry, stored in memory by frontend
- Refresh token: 7-day expiry, stored as httpOnly cookie, SHA-256 hashed in DB, rotated on every use
- Password: BCrypt strength 12

## API
All endpoints under `/api/v1`. Response envelope:
```json
{ "status": "success", "data": <payload>, "message": null, "timestamp": "..." }
```

### Endpoints
| Method | Path | Auth |
|--------|------|------|
| POST | /auth/register | No (rate-limited) |
| POST | /auth/login | No (rate-limited) |
| POST | /auth/refresh | No (cookie) |
| POST | /auth/logout | Yes |
| GET | /users/me | Yes |
| PUT | /users/me | Yes |
| PUT | /users/me/skills | Yes |
| POST | /users/me/profile-pic | Yes |
| GET | /users/{userId} | No |
| POST | /projects | Yes |
| GET | /projects | No |
| GET | /projects/{id} | No |
| PUT | /projects/{id} | Yes (owner) |
| DELETE | /projects/{id} | Yes (owner) |
| GET | /projects/{id}/members | No |
| GET | /projects/me/owned | Yes |
| GET | /projects/me/joined | Yes |
| GET | /projects/me/interested | Yes |
| POST | /projects/{id}/join-requests | Yes |
| GET | /projects/{id}/join-requests | Yes (owner) |
| PUT | /projects/{id}/join-requests/{reqId} | Yes (owner) |
| DELETE | /projects/{id}/members/me | Yes |
| DELETE | /projects/{id}/members/{userId} | Yes (owner) |
| GET | /projects/{id}/membership-status | Yes |
| POST | /projects/{id}/interest | Yes |
| DELETE | /projects/{id}/interest | Yes |
| GET | /notifications | Yes |
| GET | /notifications/unread-count | Yes |
| PUT | /notifications/{id}/read | Yes |
| PUT | /notifications/read-all | Yes |
| GET | /skills | No |
| GET | /health | No |

## Spring Boot → FastAPI concept mapping
| Spring Boot | FastAPI |
|-------------|---------|
| GlobalExceptionHandler (@ControllerAdvice) | exceptions.py + add_exception_handlers(app) |
| JwtAuthFilter (servlet filter) | get_current_user Depends() per route |
| SecurityConfig permit-all | No dependency on public routes |
| CorsConfig | CORSMiddleware in main.py |
| WebConfig static resources | StaticFiles mounted at /uploads |
| Servlet filter / request logging | LoggingMiddleware (BaseHTTPMiddleware) |
| @PostConstruct startup logic | lifespan context manager in main.py |

## How to run
```bash
cd python_backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # then fill in values
alembic upgrade head            # creates all tables + seeds skills
uvicorn app.main:app --port 8080 --reload
```

## Build order (see PROGRESS.md for status)
Phase 1: Project docs & setup (PLAN.md, PROGRESS.md, requirements.txt, .env.example)
Phase 2: Config & DB connection (config.py, database.py)
Phase 3: Alembic schema (alembic.ini, env.py, 001_initial_schema.py)
Phase 4: SQLAlchemy models (skill, user, project, join_request, notification, refresh_token)
Phase 5: Pydantic schemas (common, auth, skill, user, project, join_request, notification)
Phase 6: Cross-cutting infrastructure (utils, exceptions, middleware, jwt_service, file_storage, dependencies)
Phase 7: Business logic services (auth, notification, user, project, join_request)
Phase 8: API routers (health, auth, skills, users, projects, join_requests, notifications)
Phase 9: App entry point (main.py)
