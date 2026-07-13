# Placement Portal Application V2

A full-stack campus placement management portal built with Flask and Vue.js.

## Overview

The portal streamlines the campus placement process by connecting students, companies, and the placement cell (admin) through a single platform. Companies post job drives, students apply and progress through a structured hiring pipeline, and the admin oversees the entire process with real-time statistics and automated notifications.

## Tech Stack

| Layer          | Technology                            |
| -------------- | ------------------------------------- |
| Backend        | Flask, SQLAlchemy, Flask-JWT-Extended |
| Frontend       | Vue.js, Vue Router, Axios             |
| Database       | SQLite (via SQLAlchemy ORM)           |
| Cache          | Redis (Flask-Redis)                   |
| Async Tasks    | Celery + Redis broker                 |
| Email          | Flask-Mail (SMTP)                     |
| PDF Generation | fpdf2                                 |

## Project Structure

```
placement-portal-v2/
├── server/
│   ├── endpoints/
│   │   ├── access_routes.py       # Auth (register, login)
│   │   └── resource_routes.py     # Student, Company, Admin APIs
│   ├── controllers/
│   │   ├── account_ops.py         # User CRUD, login, block/unblock
│   │   ├── placement_ops.py       # Jobs, applications, hiring pipeline
│   │   ├── analytics_ops.py       # Dashboard statistics
│   │   └── doc_ops.py             # PDF generation
│   ├── static/                    # Generated PDFs, resumes, reports
│   ├── app.py                     # App factory + Celery setup
│   ├── config.py                  # Env-based settings
│   ├── models.py                  # SQLAlchemy models + enums
│   ├── tasks.py                   # Celery background tasks
│   ├── cache.py                   # Redis helpers
│   ├── decorator.py               # Role-based access decorator
│   ├── mail.py                    # Flask-Mail init
│   ├── security.py                # Password hashing
│   └── requirements.txt
├── client/
│   └── src/
│       ├── composables/           # useAuth, useApi, dashboards
│       ├── router/                # Vue Router + nav guard
│       ├── services/api.js        # Axios with request interceptor
│       └── views/                 # 16 Vue components
├── .env
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+
- Redis server
- SMTP credentials (for email features)

### Backend Setup

```bash
cd server
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac
pip install -r requirements.txt
```

Create a `.env` file in `server/`:

```env
SECRET_KEY=your-secret-key
DATABASE_URI=sqlite:///instance/placement.db
JWT_SECRET_KEY=your-jwt-secret
FRONTEND_URL=http://localhost:5173
MAIL_SERVER=smtp.gmail.com
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
BROKER_URL=redis://localhost:6379/0
RESULT_BACKEND=redis://localhost:6379/1
REDIS_CACHE_URL=redis://localhost:6379/2
```

Run the server:

```bash
python app.py
```

Server starts at `http://127.0.0.1:5000`.

### Frontend Setup

```bash
cd client
npm install
npm run dev
```

Frontend starts at `http://localhost:5173`.

### Celery Workers (for email tasks)

```bash
celery -A app.celery worker --loglevel=info
celery -A app.celery beat --loglevel=info
```

## Default Admin Account

| Field    | Value          |
| -------- | -------------- |
| Email    | admin@mail.com |
| Password | Admin123       |

The admin account is auto-created on first run.

## Roles

- **Admin** -- Approves companies, reviews jobs, manages students, views platform-wide statistics
- **Company** -- Posts job drives, reviews applications, schedules interviews, issues offers
- **Student** -- Browses jobs, applies, accepts/declines offers, downloads offer/placement letters

## Key Features

- **Hiring Pipeline**: Applied -> Shortlisted -> Interview -> Offer -> Hire
- **Auto-freeze**: Jobs auto-close when all slots are filled
- **Auto-refuse**: Other applications auto-rejected when a student accepts an offer
- **Interview Reminders**: Scheduled email reminders 24 hours before interviews
- **Deadline Reminders**: Notifies students about approaching application deadlines
- **Monthly Reports**: Auto-generated PDF reports emailed to admin and companies
- **CSV Export**: Students and companies can export their data via email
- **Redis Caching**: Dashboard stats and listings cached with TTL invalidation
- **PDF Generation**: Offer letters, employment contracts, and reports generated via fpdf2

## API Overview

| Group   | Base Path           | Endpoints |
| ------- | ------------------- | --------- |
| Auth    | `/api/v1/auth`      | 3         |
| Admin   | `/api/v1/admin`     | 22        |
| Company | `/api/v1/companies` | 18        |
| Student | `/api/v1/students`  | 12        |

## License

This project is for academic use.
