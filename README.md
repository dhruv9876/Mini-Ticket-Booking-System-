# TicketHub: Event Ticket Booking System

A full-stack event ticket booking app built test-first. Users browse and search upcoming events and book or cancel tickets. Admins manage events and seats.

**Stack:** Django + Django REST Framework + SimpleJWT (SQLite) · React + Vite + Tailwind CSS · pytest

## Features
- Register/login with JWT; admin-only endpoints (`is_staff`)
- Events: create, list upcoming, search (name, venue, category, date range, price range), update, delete, add seats
- Bookings: book N tickets, view my bookings, cancel (owner only, before the event starts)
- Business rules: unique event code, ticket count validation, no booking past events, price snapshot at booking time, no double cancellation, seats restored on cancel
- Booking and cancellation run inside a database transaction with a row lock to prevent overselling

## Screenshots
| Login | Events |
|---|---|
| ![Login](docs/screenshots/login.png) | ![Events](docs/screenshots/events.png) |

| My Bookings | Admin |
|---|---|
| ![My Bookings](docs/screenshots/my-bookings.png) | ![Admin](docs/screenshots/admin.png) |

## Setup

### Backend
```bash
cd backend
python -m pip install uv
python -m uv sync
python -m uv run python manage.py migrate
python -m uv run python manage.py createsuperuser   # your admin account
python -m uv run python manage.py runserver         # http://localhost:8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev                                          # http://localhost:5173
```
Optionally set `VITE_API_URL` (default `http://localhost:8000/api`).

### Run the tests
```bash
cd backend
python -m uv run python -m pytest
```

## API
| Method | Endpoint | Access |
|---|---|---|
| POST | `/api/auth/register`, `/api/auth/login` | Public |
| GET | `/api/events`, `/api/events/search` | Logged in |
| POST | `/api/events` | Admin |
| PUT/DELETE | `/api/events/:id` | Admin |
| POST | `/api/events/:id/add-seats` | Admin |
| POST | `/api/events/:id/book` | Logged in |
| GET | `/api/bookings/me` | Logged in |
| POST | `/api/bookings/:id/cancel` | Booking owner |

## Test report
The full output is in [test-report.txt](test-report.txt). Summary: **PASTE_RESULT_HERE** (e.g. 65 passed).

## My AI Usage
**Tools:** Claude (Anthropic) via the chat interface.

**How I used it:**
- Planned the project structure, API design and build order
- Drafted pytest test cases before each feature, which I ran to confirm they failed (red) before implementing
- Drafted the Django models, serializers, views and service layer, then ran the tests until they passed
- Generated the React components and Tailwind styling
- Debugged Windows environment issues (blocked executables, PowerShell syntax, uv setup)

Every AI-assisted commit carries a `Co-authored-by` trailer. The full, unedited chat history is in the `prompts/` folder.

**Reflection:** WRITE 3-4 SENTENCES IN YOUR OWN WORDS. For example: what AI sped up, what you had to fix or verify yourself, and what you learned (transactions, the 401 vs 403 difference, and so on).