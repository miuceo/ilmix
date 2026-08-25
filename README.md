# Ilmix MVP Backend 🎓

Production-ready backend API for **Ilmix** — a modern online learning platform (similar to Udemy/edX) built with FastAPI, async SQLAlchemy 2.0, PostgreSQL, Alembic, JWT authentication with Role-Based Access Control (RBAC), and containerized for deployment on Render.

---

## 🛠 Tech Stack

- **Framework**: FastAPI (Python 3.11 / 3.12)
- **Database & ORM**: SQLite (Async) with `aiosqlite` & SQLAlchemy 2.0
- **Schema Validation & Settings**: Pydantic v2 & `pydantic-settings`
- **Authentication**: JWT (Access + Refresh tokens) with bcrypt via Passlib
- **Database Migrations**: Alembic (async SQLite configuration)
- **Deployment**: Render Blueprint (`render.yaml`), Native Python runtime, or Docker
- **Testing**: Pytest, `pytest-asyncio`, `httpx` (async in-memory testing)

---

## ⚡ Quick Start (Local Development)

1. **Create and activate virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Copy environment variables**:
   ```bash
   cp .env.example .env
   ```

3. **Run Alembic migrations** (or let the app auto-create tables on startup):
   ```bash
   alembic upgrade head
   ```

4. **Seed initial sample data**:
   ```bash
   python -m scripts.seed
   ```

5. **Start development server**:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

The API will be live at:
- **Swagger Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc Documentation**: [http://localhost:8000/redoc](http://localhost:8000/redoc)
- **Health Check**: [http://localhost:8000/health](http://localhost:8000/health)

---

## 🧪 Running Tests

Run the test suite:

```bash
pytest -v
```

All test cases run asynchronously using an in-memory SQLite async engine (`sqlite+aiosqlite:///:memory:`).

---

## 🔐 Default Seeded Accounts

| Role | Email | Password | Permissions |
| :--- | :--- | :--- | :--- |
| **Admin** | `admin@ilmix.com` | `Password123!` | Manage categories, manage all courses/lessons |
| **Instructor** | `sarah@ilmix.com` | `Password123!` | Create & manage authored courses & lessons |
| **Student** | `student@ilmix.com` | `Password123!` | View courses, enroll, track progress, leave reviews |

---

## 🚀 Deploying to Render

### Option A: Render Blueprint (1-Click Deployment via GitHub)

1. Push your repository to GitHub.
2. In your [Render Dashboard](https://dashboard.render.com/):
   - Click **New +** → **Blueprint**.
   - Select your GitHub repository.
   - Render detects [`render.yaml`](file:///Users/miuceo/.gemini/antigravity/scratch/ilmix-backend/render.yaml) automatically.
3. Click **Apply**. Render will install dependencies, run migrations, and launch your API service!

---

### Option B: Manual Web Service Setup on Render

1. On [Render Dashboard](https://dashboard.render.com/):
   - Click **New +** → **Web Service**.
   - Select your GitHub repository.
2. Fill in the settings:
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
3. Add Environment Variables (under the **Environment** tab):
   - `DATABASE_URL`: `sqlite+aiosqlite:///./ilmix.db`
   - `JWT_SECRET`: Generate a secure string (e.g. `openssl rand -hex 32`)
   - `JWT_ALGORITHM`: `HS256`
   - `ENVIRONMENT`: `production`
   - `DEBUG`: `False`
   - `CORS_ORIGINS`: `*` (or your frontend domain)
4. Click **Deploy Web Service**. Render will build and launch the API!

```
ilmix-backend/
├── alembic/                      # Database migrations
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│       └── 001_initial_tables.py
├── app/
│   ├── main.py                   # FastAPI app factory, CORS, health & root routes
│   ├── core/
│   │   ├── config.py             # Pydantic v2 settings (.env loader)
│   │   ├── dependencies.py       # DB session, auth, and role-based permissions
│   │   └── security.py           # Password hashing & JWT generation/decoding
│   ├── db/
│   │   ├── base.py               # DeclarativeBase
│   │   └── session.py            # Async engine & sessionmaker
│   ├── models/                   # SQLAlchemy 2.0 models
│   │   ├── category.py
│   │   ├── course.py
│   │   ├── enrollment.py
│   │   ├── lesson.py
│   │   ├── progress.py
│   │   ├── review.py
│   │   └── user.py
│   ├── schemas/                  # Pydantic v2 request/response schemas
│   │   ├── category.py
│   │   ├── course.py
│   │   ├── enrollment.py
│   │   ├── lesson.py
│   │   ├── progress.py
│   │   ├── review.py
│   │   └── user.py
│   ├── crud/                     # Async database queries and operations
│   │   ├── category.py
│   │   ├── course.py
│   │   ├── enrollment.py
│   │   ├── lesson.py
│   │   ├── progress.py
│   │   ├── review.py
│   │   └── user.py
│   └── api/
│       └── v1/                   # REST API version 1 routers
│           ├── auth.py
│           ├── categories.py
│           ├── courses.py
│           ├── enrollment.py
│           ├── lessons.py
│           ├── progress.py
│           └── reviews.py
├── scripts/
│   ├── entrypoint.sh             # Auto-migrates and starts server in Docker
│   └── seed.py                   # Seeds users, categories, courses, and lessons
├── tests/                        # Comprehensive async pytest test suite
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_categories.py
│   ├── test_courses.py
│   ├── test_enrollment_progress.py
│   └── test_lessons.py
├── .env.example                  # Template of environment variables
├── alembic.ini                   # Alembic configuration
├── docker-compose.yml            # Local dev stack (PostgreSQL + FastAPI)
├── Dockerfile                    # Multi-stage production build
├── render.yaml                   # Render Blueprint (Web service + Managed PostgreSQL)
└── requirements.txt              # Pinned dependencies
```

---

## ⚡ Quick Start (Local Development)

### Option 1: Using Docker Compose (Recommended)

Start the PostgreSQL database and FastAPI backend with a single command:

```bash
docker compose up --build
```

The server will automatically run Alembic migrations on startup and be accessible at:
- **API Docs (Swagger UI)**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)
- **Health Check**: [http://localhost:8000/health](http://localhost:8000/health)

To seed initial sample data into the running Docker database:
```bash
docker compose exec api python -m scripts.seed
```

---

### Option 2: Running Locally with Python Virtualenv

1. **Clone and create virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Configure environment variables**:
   ```bash
   cp .env.example .env
   ```

3. **Start a local PostgreSQL instance** and set `DATABASE_URL` in `.env`:
   ```env
   DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/ilmix_db
   ```

4. **Run Alembic migrations**:
   ```bash
   alembic upgrade head
   ```

5. **Seed initial sample data (optional)**:
   ```bash
   python -m scripts.seed
   ```

6. **Start development server**:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

---

## 🧪 Running Tests

Run the full automated test suite using `pytest`:

```bash
pytest -v
```

All test cases run asynchronously using an in-memory SQLite async engine (`sqlite+aiosqlite:///:memory:`), ensuring isolated, fast, and deterministic test runs without requiring an active PostgreSQL instance.

---

## 🔐 Default Seeded Accounts

When running `python -m scripts.seed`, the following accounts are created:

| Role | Email | Password | Permissions |
| :--- | :--- | :--- | :--- |
| **Admin** | `admin@ilmix.com` | `Password123!` | Manage categories, manage all courses/lessons |
| **Instructor** | `sarah@ilmix.com` | `Password123!` | Create & manage authored courses & lessons |
| **Student** | `student@ilmix.com` | `Password123!` | View courses, enroll, track progress, leave reviews |

---

## 📡 REST API Reference (`/api/v1`)

### 🔑 Authentication (`/api/v1/auth`)
- `POST /auth/register` — Register a new account (`full_name`, `email`, `password`, `role`).
- `POST /auth/login` — Login with `email` and `password` to receive `access_token` and `refresh_token`.
- `POST /auth/refresh` — Exchange a valid `refresh_token` for a new access token.
- `GET /auth/me` — Protected; returns profile details of currently authenticated user.

### 🏷️ Categories (`/api/v1/categories`)
- `GET /categories` — Public; list all course categories.
- `POST /categories` — **Admin only**; create a new category (`name`, optional `slug`).

### 📚 Courses (`/api/v1/courses`)
- `GET /courses` — Public; list published courses with optional query parameters:
  - `category`: Filter by category ID or slug
  - `search`: Case-insensitive search on title/description
  - `page` (default: 1) & `limit` (default: 10): Pagination
- `GET /courses/{slug}` — Public / Protected; get full course detail:
  - Preview lessons (`is_preview=true`) display `video_url` to everyone.
  - Non-preview lessons have `video_url: null` unless user is enrolled or course author.
  - Returns `is_enrolled` status and current `progress_percentage`.
- `POST /courses` — **Instructor or Admin**; create a new course.
- `PUT /courses/{id}` — **Course Owner or Admin**; update course details.
- `DELETE /courses/{id}` — **Course Owner or Admin**; delete course and its lessons.

### 🎬 Lessons (`/api/v1/lessons`)
- `POST /courses/{course_id}/lessons` — **Course Owner or Admin**; add a lesson.
- `PUT /lessons/{id}` — **Course Owner or Admin**; update lesson title, video URL, order, preview status.
- `DELETE /lessons/{id}` — **Course Owner or Admin**; remove lesson.
- `GET /lessons/{id}` — Protected; view lesson details with `video_url` (accessible if enrolled, preview lesson, or owner).

### 🎓 Enrollment (`/api/v1`)
- `POST /courses/{id}/enroll` — Authenticated; enroll current user into course (instant free access).
- `GET /users/me/courses` — Authenticated; list user's enrolled courses with dynamic completion percentages.

### 📈 Progress Tracking (`/api/v1`)
- `POST /lessons/{id}/complete` — Authenticated; mark a lesson as completed.
- `GET /courses/{id}/progress` — Authenticated; get overall course completion `%` and completed lesson count.

### ⭐ Reviews (`/api/v1/courses/{course_id}/reviews`)
- `GET /courses/{course_id}/reviews` — Public; list all reviews for a course.
- `POST /courses/{course_id}/reviews` — Authenticated; leave or update a course review (`rating` 1–5, `comment`).

---

## 🚀 Deployment to Render

### Method 1: Connecting via GitHub Repository (Render Blueprint)

1. Push your repository to GitHub.
2. In your [Render Dashboard](https://dashboard.render.com/):
   - Click **New +** → **Blueprint**.
   - Select your GitHub repository.
   - Render will detect [`render.yaml`](file:///Users/miuceo/.gemini/antigravity/scratch/ilmix-backend/render.yaml) automatically.
3. Render will provision:
   - A **Managed PostgreSQL database** (`ilmix-db`)
   - A **Web Service** (`ilmix-backend`) using the multi-stage Docker build.
4. Click **Apply**. Render will automatically build the Docker image, run migrations via `scripts/entrypoint.sh`, and start your API!

---

### Method 2: Manual Web Service Setup on Render

1. Create a **PostgreSQL** database on Render:
   - Name: `ilmix-db`
   - Copy the **Internal Database URL** (e.g. `postgres://user:pass@host/db`).
2. Create a new **Web Service** on Render:
   - Select **Build and deploy from a Git repository**.
   - Runtime: **Docker** (Render uses the `Dockerfile` in the root).
   - Set the following Environment Variables in the Render Web Service settings:
     - `DATABASE_URL`: Your PostgreSQL connection string (Render `postgres://` URLs are automatically handled and converted to `postgresql+asyncpg://` by the backend).
     - `JWT_SECRET`: Random 64-character string (e.g. generated via `openssl rand -hex 32`).
     - `JWT_ALGORITHM`: `HS256`
     - `ENVIRONMENT`: `production`
     - `DEBUG`: `False`
     - `CORS_ORIGINS`: Your frontend domain (e.g. `https://ilmix.com,https://app.ilmix.com`).
3. Deploy the service. Once built, the service will pass healthchecks at `/health` and serve the API.

---

### Method 3: Pushing Pre-built Docker Image to a Registry (Docker Hub / GitHub Container Registry)

1. **Build image locally**:
   ```bash
   docker build -t yourusername/ilmix-backend:latest .
   ```
2. **Push image to Docker Hub**:
   ```bash
   docker push yourusername/ilmix-backend:latest
   ```
3. **Deploy on Render**:
   - In Render, create **New +** → **Web Service** → **Deploy an existing image from a registry**.
   - Specify `yourusername/ilmix-backend:latest`.
   - Provide the same environment variables as above.
