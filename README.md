# JRBA Backend Developer Assessment

**Register Number:** 711123106038

**GitHub Repository:** https://github.com/Mashvi/jrba-backend-711123106038

## Project Overview

A Library Management Backend built using Python, Flask and SQLite. It manages books, members and loans, including borrowing, returning, overdue tracking and fine calculation.

## Technologies Used

- Python 3
- Flask
- SQLite (`sqlite3`)
- Pytest
- GitHub Actions

## Project Structure

```text
jrba-backend-711123106038/
├── .github/
│   └── workflows/
│       └── tests.yml
├── tests/
│   ├── test_api.py
│   └── test_loans.py
├── app.py
├── loans.py
├── schema.sql
├── seed.sql
├── queries.sql
├── requirements.txt
├── BUGS.md
├── README.md
└── .gitignore
```

## Setup Instructions

1. Clone the repository:

   `git clone https://github.com/Mashvi/jrba-backend-711123106038.git`

2. Navigate into the project:

   `cd jrba-backend-711123106038`

3. Create and activate a virtual environment:

   `python -m venv .venv`

   Windows PowerShell: `.venv\Scripts\Activate.ps1`

4. Install dependencies:

   `pip install -r requirements.txt`

5. Start the Flask application:

   `python app.py`

The application runs locally at `http://127.0.0.1:5000`.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/books` | List books |
| GET | `/books?category=Tamil` | Filter books |
| GET | `/books?search=keyword` | Search books |
| GET | `/books/<id>` | Get one book |
| POST | `/books` | Create a book |
| PUT | `/books/<id>` | Update a book |
| DELETE | `/books/<id>` | Delete a book |
| POST | `/loans` | Borrow a book |
| POST | `/loans/<id>/return` | Return a book |
| GET | `/members/<id>/summary` | Member loan summary |

**API Key:** Write operations require the `X-API-Key` header. The default development key is `kalvi-dev-key`. Set `LIBRARY_API_KEY` to configure another key.

## Running Tests

Run all automated tests:

`pytest -v`

The test suite covers API endpoints, input validation, authentication, loan rules, overdue calculations and fine limits.

## GitHub Actions

Automated tests run on every push and pull request through GitHub Actions.

## Bug Fix Documentation

See [BUGS.md](BUGS.md) for the six intentional bugs identified and fixed in Task 4.