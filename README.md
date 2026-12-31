# EventLens

EventLens is a full-stack event-log search application built with Django REST Framework, React, Vite, Tailwind CSS, and SQLite.

## Features

- Secure `.tgz` upload and streaming archive parsing
- 676-file / 103,520-record supplied dataset import
- SHA-256 archive deduplication
- Exact-match AND filtering across all 15 fields
- Indexed Django ORM queries and paginated results
- Live import statistics and backend search timing
- Drag-and-drop React interface with expandable event details
- Docker Compose deployment

## Dataset format

The supplied archive contains 676 extensionless files under `events/`. Every valid record is one whitespace-separated line with this 15-field order:

`serialno version account-id instance-id srcaddr dstaddr srcport dstport protocol packets bytes starttime endtime action log-status`

The inspected dataset contains 103,520 valid records and 0 malformed records.

## Project structure

```text
backend/
  config/
  events/
    services/
    migrations/
    tests.py
  requirements.txt
frontend/
  src/
    services/
    App.jsx
    index.css
docker-compose.yml
README.md
```

## Local setup

Prerequisites: Python 3.12+, Node.js 20+, npm.

### Backend

```powershell
cd backend
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

To import the supplied archive without using HTTP:

```powershell
python manage.py shell -c "from django.core.files.uploadedfile import SimpleUploadedFile; from events.services.archive_processor import process_upload; f=open(r'C:\Users\SHANMUKH\Downloads\Aceable_Event_Search\events.tgz','rb'); u=SimpleUploadedFile('events.tgz',f.read(),'application/gzip'); f.close(); print(process_upload(u))"
```

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

Set `VITE_API_BASE_URL` to a different backend URL if needed.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health/` | Health check |
| POST | `/api/events/upload/` | Multipart `.tgz` upload |
| GET or POST | `/api/events/search/` | Exact-match search and pagination |
| GET | `/api/events/stats/` | Dataset and import statistics |

Example search:

```text
GET /api/events/search/?srcaddr=212.6.1.20&action=REJECT&page=1&page_size=25
```

Supported filters:

`serialno`, `version`, `account-id`, `instance-id`, `srcaddr`, `dstaddr`, `srcport`, `dstport`, `protocol`, `packets`, `bytes`, `starttime`, `endtime`, `action`, `log-status`.

Aliases `account_id` and `log_status` are also accepted. Empty values are ignored and populated fields are combined with AND.

## Docker

```powershell
docker compose up --build
```

- Frontend: `http://localhost:5173`
- Backend: `http://localhost:8000`

The SQLite database is stored in the `eventlens-db` Docker volume. Stop without removing data:

```powershell
docker compose down
```

Restart and preserve the volume:

```powershell
docker compose up
```

Add `-v` only when intentionally deleting the database:

```powershell
docker compose down -v
```

## Testing

```powershell
cd backend
python manage.py test
```

Run frontend build:

```powershell
cd frontend
npm run build
```

Start Locust:

```powershell
cd backend
locust -f locustfile.py --host http://127.0.0.1:8000
```

Open `http://localhost:8089`, configure at least 10 users, and run.

## Actual benchmark results

Recorded on the supplied 103,520-record SQLite dataset in this environment:

- Archive import: 676 files, 103,520 records, 34.414 seconds, 0 invalid records
- Live combined search: `srcaddr=212.6.1.20&action=REJECT` returned 1 record in 2.972 ms
- Concurrent benchmark: 240 requests with 12 workers
- Successful requests: 240
- Failed requests: 0
- Average response time: 87.849 ms
- Median response time: 62.933 ms
- 95th percentile response time: 156.450 ms
- Throughput: 134.56 requests/second

These are measured results, not simulations.

## Database migration

SQLite is suitable for this read-heavy application. Django settings accept `DB_ENGINE` and `DB_NAME`. For PostgreSQL, set the engine and database variables in a deployment-specific settings/environment configuration and add `psycopg` to requirements. Ordinary search traffic uses no writes, but SQLite should not be used for distributed writers or high-volume concurrent imports.
