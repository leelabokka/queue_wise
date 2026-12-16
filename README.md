# QueueWise

Appointment and queue management for a city services centre.

## Stack
- Backend: Django 5.2, Django REST Framework, django-filter, SimpleJWT, CORS headers
- Database: SQLite for local development (use PostgreSQL for production row-lock guarantees)
- Frontend: React + Vite + React Router

## Run on Windows PowerShell

### 1. Backend (Terminal 1)
```powershell
cd QueueWise_Complete\backend
py -m venv env
.\env\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_services
python manage.py runserver 8000
```

### 2. Frontend (Terminal 2)
```powershell
cd QueueWise_Complete\frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Open http://localhost:3000

## Demo accounts
After running `python manage.py seed_services --with-demo-users`:
- Citizen: `Meera` / `secret123`
- Staff: `Arjun` / `secret123`

The seed command updates service records and does not delete existing users or bookings.

## Important
SQLite is convenient for local learning but does not provide effective `SELECT ... FOR UPDATE` row locking. For production-grade simultaneous booking protection, configure PostgreSQL. The application uses atomic transactions and database uniqueness constraints; PostgreSQL is recommended for the full locking guarantee.

## Main endpoints
- `GET /api/services/`
- `GET /api/services/<id>/`
- `GET /api/departments/`
- `GET /api/services/<id>/availability/?date=YYYY-MM-DD`
- `POST /api/users/register/`
- `POST /api/users/login/`
- `POST /api/users/logout/`
- `GET /api/users/profile/`
- `POST /api/bookings/`
- `GET /api/bookings/`
- `GET /api/bookings/<id>/`
- `POST /api/bookings/<id>/cancel/`
- `GET /api/counter/services/`
- `GET /api/counter/queue/?date=YYYY-MM-DD`
- `POST /api/counter/bookings/<id>/advance/`
- `POST /api/counter/bookings/<id>/no-show/`
- `GET /api/counter/dashboard/?date=YYYY-MM-DD`
