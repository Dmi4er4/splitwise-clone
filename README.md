# Splitwise Clone

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

A full-stack application for managing split expenses between group members, built with Python FastAPI backend and React TypeScript frontend.

## Overview

- Register and authenticate users
- Create and manage expense groups
- Add members to groups
- Create expenses with equal or custom splits
- View expense history and balance summaries

## Quick Start (Docker)

```bash
docker compose up --build
```

| Service  | URL                        |
|----------|----------------------------|
| Frontend | http://localhost:3000       |
| Backend  | http://localhost:8000       |
| API Docs | http://localhost:8000/docs  |

To stop:

```bash
docker compose down
```

## Local Development

### Prerequisites

- Python 3.11+
- Node.js 18+
- npm

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m app.db.init_db
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

### Client Library

```bash
cd client-lib
npm install
npm run build
```

## API

See [docs/API.md](docs/API.md) for full API documentation.

### Endpoints

| Group           | Endpoints                                              |
|-----------------|--------------------------------------------------------|
| Authentication  | `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me` |
| Groups          | `GET/POST /api/groups/`, `GET/PUT/DELETE /api/groups/{id}`, members |
| Expenses        | `POST/GET /api/groups/{id}/expenses`, `GET /api/groups/{id}/balance` |

Interactive docs: Swagger UI at `/docs`, ReDoc at `/redoc`.

## Testing

```bash
# All tests
make test

# With coverage
make test-coverage

# Type checks
make type-check

# Everything
make all
```

See the [Makefile](Makefile) for all available commands.

## Architecture

```
splitwise-clone/
├── backend/          # Python FastAPI service
├── frontend/         # React TypeScript app
├── client-lib/       # TypeScript client library
└── docs/             # Documentation
```

**Tech stack**: FastAPI, SQLAlchemy 2.0 (async), Pydantic v2, React 18, TanStack Query, TailwindCSS, Vite.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for details.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
