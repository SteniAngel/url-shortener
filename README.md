# URL Shortener

A polished React + TypeScript frontend with a FastAPI backend for generating, sharing, and analyzing short URLs.

## Project Overview
This repository contains a full-stack URL shortener application. The frontend is built with React, TypeScript, and Vite, while the backend uses FastAPI and SQLite.

Users can create short links, copy them to the clipboard, view recent URLs in a responsive table, and inspect click analytics.

## Features
- Responsive homepage for quick URL shortening
- Backend-generated short codes and click tracking
- Copy-to-clipboard support for shortened links
- Recent URL table with pagination and analytics expansion
- Analytics charts for click activity and performance
- Backend tests with Pytest and frontend tests with Vitest

## Project Structure
- `backend/` — FastAPI app, SQLite persistence, repository layer, and backend tests
- `frontend/` — Vite-powered React app, TypeScript source, UI components, and frontend tests
- `screenshots/` — placeholder folder for submission screenshots

## Requirements
- Python 3.10+
- Node.js 18+
- npm

## Setup
### Backend
```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python seed.py
python -m uvicorn main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Windows Notes
If PowerShell blocks npm script execution, use one of these options.

#### Option 1: Use `npm.cmd`
```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

#### Option 2: Use the included batch helper
```powershell
cd frontend
.\run-dev.bat
```
This helper runs Vite directly via `node` and avoids PowerShell execution policy issues.

## Environment Configuration
The backend database path can be configured with:
```bash
set URL_SHORTENER_DB=./backend/urls.db
```

The frontend API base URL can be configured through Vite environment variables in `frontend/.env`:
```bash
VITE_API_BASE_URL=http://localhost:8000
VITE_SHORT_URL_BASE=http://localhost:8000
```

## Testing
### Backend
```bash
cd backend
pytest
```

### Frontend
```bash
cd frontend
npm test
```
## Tech Stack
### Frontend
- React
- TypeScript
- Vite
- CSS

### Backend
- FastAPI
- SQLite
- SQLAlchemy

### Testing
- Pytest
- Vitest

## API Endpoints

| Method | Endpoint | Description |
|----------|----------|-------------|
| POST | /shorten | Create a short URL |
| GET | /{short_code} | Redirect to original URL |
| GET | /analytics/{short_code} | Get click analytics |
| GET | /urls | Get recent URLs |

## Screenshots

### Homepage
![Homepage](screenshots/homepage.jpeg)

### Analytics
![Analytics](screenshots/analytics.jpeg)

### Mobile View
![Mobile View](screenshots/mobileview.jpeg)

### Tests
![Tests](screenshots/statistics.jpeg)

## Assumptions
- The app runs locally using the default backend API endpoint: `http://localhost:8000`
- SQLite is used for persistence, storing data in `backend/urls.db`
- No additional backend `.env` file is required for default operation
- The frontend communicates with the backend API from the `frontend/` folder
- Windows users may use `npm.cmd` or `./run-dev.bat` if PowerShell blocks npm scripts

## Time Spent
Estimated 4–6 hours for development, styling, testing, and documentation.

## Author
- Name: Stebin Angel S
- Email: steniangels@gmail.com
- GitHub: [your-github-username]


