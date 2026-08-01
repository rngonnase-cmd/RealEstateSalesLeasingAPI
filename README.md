# Real Estate Sales & Leasing Management System (API-Based)

A backend-only **Django REST Framework** capstone project implementing a real estate
sales & leasing platform: agent onboarding/approval, property listings, search &
filtering, favorites, inquiries, inspection bookings, reviews, notifications, and
analytics — with JWT authentication and role-based access control.

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Django 6, Django REST Framework |
| Database | SQLite (dev, default) / PostgreSQL (production, optional) |
| Auth | JWT via `djangorestframework-simplejwt` |
| Filtering | `django-filter` + DRF `SearchFilter` / `OrderingFilter` |
| API Docs | Swagger & ReDoc via `drf-yasg` |
| File Storage | Local media storage (`MEDIA_ROOT`) |
| Images | Pillow |
| CORS | `django-cors-headers` |

## Project Structure

```
core/            project settings, root urls, shared permissions, analytics & admin-management views
accounts/        custom User model, JWT auth, registration, login, password reset, email verification
agents/          agent onboarding, admin approval/rejection
categories/      property categories (CRUD, slugs)
properties/      property listings, images, search & filtering
favorites/       wishlist / saved properties
inquiries/       buyer/renter inquiries and agent responses
inspections/     inspection appointment booking & status tracking
reviews/         property & agent ratings/reviews
notifications/   in-app notification records
docs/            ER diagram, SQL schema dump, Postman collection
```

## Setup

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env              # edit as needed
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The API is served at `http://localhost:8000/api/`.

### Switching to PostgreSQL

Set the following in `.env` and re-run migrations:

```
DB_ENGINE=postgres
DB_NAME=realestate
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
```

## API Documentation

- Swagger UI: `GET /swagger/`
- ReDoc: `GET /redoc/`
- Raw OpenAPI schema: `GET /swagger.json`
- Postman collection: `docs/Real_Estate_API.postman_collection.json`

## User Roles

| Role | Description |
|---|---|
| **Admin** | Approves/rejects agents, manages users/categories/properties, suspends listings, manages featured listings, views platform analytics & all inquiries |
| **Agent** | Must be approved before creating listings; manages own listings, images, and inquiry responses; views own analytics |
| **User** | Registers, browses/searches properties, saves favorites, submits inquiries, books inspections, leaves reviews |

## Core Endpoints

### Authentication (`/api/auth/`)
| Method | Endpoint | Description |
|---|---|---|
| POST | `register/` | Register a new user |
| POST | `login/` | Obtain JWT access/refresh tokens |
| POST | `logout/` | Blacklist refresh token |
| POST | `refresh/` | Refresh an access token |
| POST | `reset-password/` | Request a password reset token |
| PATCH | `reset-password/confirm/` | Confirm password reset |
| POST | `verify-email/` | Verify email with token |
| GET/PATCH | `profile/` | View/update own profile |

### Agents
| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/agents/register/` | Apply to become an agent |
| GET/PATCH | `/api/agents/me/` | View/update own agent profile |
| GET | `/api/agents/` | List approved agents (public) |
| GET | `/api/agents/{id}/` | Agent detail |
| GET | `/api/admin/agents/pending/` | Admin: view pending applications |
| PATCH | `/api/admin/agents/{id}/approve/` | Admin: approve agent |
| PATCH | `/api/admin/agents/{id}/reject/` | Admin: reject agent |

### Categories (`/api/categories/`)
Standard CRUD — list/retrieve public, create/update/delete admin only.

### Properties (`/api/properties/`)
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/properties/` | List/search/filter published listings |
| POST | `/api/properties/` | Create listing (approved agents only) |
| GET | `/api/properties/{id}/` | Retrieve (increments view count) |
| PUT/PATCH | `/api/properties/{id}/` | Update (owner agent or admin) |
| DELETE | `/api/properties/{id}/` | Delete (owner agent or admin) |
| POST | `/api/properties/{id}/images/` | Upload additional images |

**Search & filter query params:** `search`, `city`, `state`, `country`, `category`,
`min_price`, `max_price`, `bedrooms`, `bathrooms`, `status`, `featured`, `ordering`.

### Favorites (`/api/favorites/`)
`GET` list, `POST` save, `DELETE /{id}/` remove — all scoped to the authenticated user.

### Inquiries (`/api/inquiries/`)
`POST` submit (public), `GET` list (agent/admin/owner scoped), `GET /{id}/` retrieve,
`PATCH /{id}/respond/` agent responds.

### Inspections (`/api/inspections/`)
`POST` book, `GET` list, `PATCH /{id}/status/` agent updates status.

### Reviews (`/api/reviews/`)
`POST` create (authenticated), `GET` list (filter by `?property=` or `?agent=`).

### Notifications (`/api/notifications/`)
`GET` list own notifications, `PATCH /{id}/read/` mark as read.

### Analytics
- `GET /api/analytics/agent/` — agent's total listings, views, inquiries, conversion rate
- `GET /api/analytics/admin/` — platform totals & most-viewed properties

### Admin Management
- `/api/admin/users/`, `/api/admin/users/{id}/` — manage users
- `/api/admin/properties/` — view all listings including drafts
- `PATCH /api/admin/properties/{id}/suspend/` — suspend a listing
- `PATCH /api/admin/properties/{id}/feature/` — toggle featured status
- `/api/admin/inquiries/` — view all inquiries/messages

## Validation Rules Implemented

- Price and bedroom/bathroom counts cannot be negative
- Only **approved** agents can create property listings
- Email addresses must be unique
- Draft listings are hidden from public listing/search results

## Security

- JWT authentication (`SimpleJWT`) with access/refresh rotation and blacklist-on-logout
- Passwords hashed via Django's password hasher and validated with Django's built-in validators
- Role-based permission classes (`core/permissions.py`): `IsAdmin`, `IsAgent`,
  `IsApprovedAgent`, `IsAdminOrReadOnly`, `IsOwnerOrAdmin`
- DRF throttling: 60/min for anonymous users, 180/min for authenticated users

## Testing

```bash
python manage.py test
```

29 automated tests cover authentication, category permissions, agent
registration/approval, property CRUD/permissions/validation/search, favorites,
and the inquiry submission/response flow.

## Deliverables (per PRD Section 13)

- Source code — this repository
- `README.md` — this file
- ER Diagram — `docs/ER_DIAGRAM.md`
- API Documentation — Swagger (`/swagger/`), ReDoc (`/redoc/`)
- Postman Collection — `docs/Real_Estate_API.postman_collection.json`
- Database Schema — `docs/DATABASE_SCHEMA.sql`
- Test cases — `*/tests.py` in each app (run with `python manage.py test`)

## Notes on Scope

This implementation covers PRD Sections 1–8, 10, and 11 (objectives, tech stack,
roles, all core features 4.1–4.11, recommended packages, validation rules, and
testing). Section 9's bonus/advanced features (AI recommendations, real-time chat,
Docker/CI-CD, Redis/Celery, etc.) are intentionally out of scope for this base
implementation and are natural next steps for extension.
