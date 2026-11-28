# Reading List REST API – DevOps Final Project

## Project Overview

A Python-based REST API for managing a personal reading list, developed as part of the Bar-Ilan University DevOps final project.

The application provides full CRUD functionality, strict data validation, automated testing, thread-safe in-memory storage, and a dedicated health check endpoint.

The project serves as the application foundation for future containerization, CI/CD automation, Kubernetes orchestration, and deployment to AWS EKS.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Programming language |
| FastAPI | REST API framework |
| Pydantic | Data validation |
| Uvicorn | ASGI application server |
| Pytest | Automated testing |
| HTTPX | HTTP testing dependency |
| Git | Version control |
| GitHub | Source code management |
| Ubuntu | Development environment |
| VS Code | Development IDE |

## Project Structure

```
devops-project/
├── app/
│   ├── __init__.py
│   └── main.py
├── tests/
│   ├── __init__.py
│   └── test_books.py
├── .gitignore
├── README.md
├── requirements.txt
└── requirements-dev.txt
```

## Installation

### Prerequisites

- Python 3.12
- Python pip and venv
- Git
- curl
- jq (optional, for JSON formatting)

### Clone the Repository

```bash
git clone https://github.com/OrelMelech/devops-project.git
cd devops-project
```

### Create a Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install Development Dependencies

```bash
python -m pip install -r requirements-dev.txt
```

### Verify Dependencies

```bash
python -m pip check
```

## Running the Application

### Development Mode

```bash
python -m uvicorn app.main:app --reload
```

The application is available at:

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- OpenAPI: http://127.0.0.1:8000/openapi.json

### Production Dependency Installation

```bash
python -m pip install -r requirements.txt
```

### Run Without Development Reload

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

## API Endpoints

| Method | Endpoint | Description | Success Code |
|---|---|---|---|
| GET | /healthz | Application health check | 200 |
| POST | /books | Create a book | 201 |
| GET | /books | Retrieve all books | 200 |
| GET | /books/{book_id} | Retrieve a specific book | 200 |
| PUT | /books/{book_id} | Replace an existing book | 200 |
| DELETE | /books/{book_id} | Delete a book | 204 |

## Data Model

Example book representation:

```json
{
  "id": 1,
  "title": "Docker Deep Dive",
  "author": "Nigel Poulton",
  "year": 2025,
  "read": false
}
```

### Validation Rules

| Field | Type | Required | Validation |
|---|---|---|---|
| id | Integer | Server-generated | Unique within the process lifetime and immutable |
| title | String | Yes | 1–200 characters |
| author | String | Yes | 1–100 characters |
| year | Integer or null | No | Between 0 and the current year |
| read | Boolean | No | Defaults to false |

Strict validation prevents implicit conversion of invalid input types.

Book identifiers are generated exclusively by the server. Client-provided identifiers are ignored.

The PUT operation performs a full replacement. Omitted optional fields are reset to their default values.

## API Usage Examples

### Health Check

```bash
curl -sS http://127.0.0.1:8000/healthz
```

Expected response:

```json
{"status":"ok"}
```

### Create a Book

```bash
curl -sS -i -X POST http://127.0.0.1:8000/books -H 'Content-Type: application/json' -d '{"title":"Docker Deep Dive","author":"Nigel Poulton","year":2025}'
```

Expected status: `201 Created`

The response includes the generated book ID and a Location header.

### Retrieve All Books

```bash
curl -sS http://127.0.0.1:8000/books | jq .
```

Books are returned in insertion order, oldest first.

### Retrieve a Specific Book

```bash
curl -sS http://127.0.0.1:8000/books/1 | jq .
```

### Update a Book

```bash
curl -sS -i -X PUT http://127.0.0.1:8000/books/1 -H 'Content-Type: application/json' -d '{"title":"Docker Deep Dive","author":"Nigel Poulton","year":2025,"read":true}'
```

### Delete a Book

```bash
curl -sS -i -X DELETE http://127.0.0.1:8000/books/1
```

Expected status: `204 No Content`

## Error Handling

| Status Code | Description |
|---|---|
| 200 | Successful retrieval or update |
| 201 | Resource successfully created |
| 204 | Resource successfully deleted |
| 404 | Requested book does not exist |
| 422 | Invalid request data or path parameter |

Example of a missing resource:

```json
{
  "detail": "no book with id 999"
}
```

Invalid requests return structured validation errors containing a `detail` field.

## Storage and Thread Safety

The application uses an in-memory Python dictionary to store books.

A server-side incremental counter generates book identifiers. Deleted identifiers are not reused during the lifetime of the application process.

A threading lock protects shared storage operations and identifier generation against concurrent access within a single process.

## Automated Testing

Install development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run all tests:

```bash
python -m pytest -v
```

Run tests in compact mode:

```bash
python -m pytest -q
```

### Test Coverage Areas

- Health check endpoint
- Book creation and default values
- Book retrieval and insertion order
- Full resource replacement
- Book deletion
- Identifier generation and reuse prevention
- Missing resources
- Invalid JSON requests
- Strict data validation
- Boundary values
- Invalid path parameters
- Storage isolation between tests

### Latest Verified Test Results

```
34 passed, 1 warning
```

All 34 automated tests passed successfully in both the original development environment and a newly created virtual environment.

## Concurrent Request Testing

The application was tested using 100 POST requests with up to 20 concurrent requests.

Observed results:

- 100 successful HTTP 201 responses.
- 100 books successfully stored.
- 100 unique book identifiers.
- 100 unique book titles.

These results demonstrate successful concurrent creation in the tested single-process configuration.

## Dependency Management

The project separates runtime and development dependencies.

### requirements.txt

Contains the dependencies required to run the application:

- FastAPI
- Uvicorn
- Pydantic

### requirements-dev.txt

Includes runtime dependencies and additional testing dependencies:

- Pytest
- HTTPX

Direct dependency versions are pinned to improve installation consistency.

Both clean development and runtime-only environments were successfully tested.

## Known Limitations

- Application data is stored in memory and is lost when the process restarts.
- Book identifiers reset when the process restarts.
- Thread safety is limited to a single application process.
- Multiple workers or Kubernetes replicas do not share application state.
- Transitive dependency versions are not fully locked.
- The current test suite produces a non-blocking Starlette TestClient deprecation warning.
- Authentication and authorization are not currently implemented.

## Project Roadmap

- [x] Repository initialization
- [x] Python virtual environment
- [x] REST API implementation
- [x] CRUD operations
- [x] Strict input validation
- [x] Thread-safe storage
- [x] Automated testing
- [x] Concurrent request testing
- [x] Dependency management
- [x] Clean environment verification
- [x] Runtime-only environment verification
- [ ] Final source control verification
- [ ] Docker containerization
- [ ] CI/CD pipeline
- [ ] Kubernetes deployment
- [ ] AWS EKS deployment

## Project Status

Task 1: REST API implementation and testing completed. Final documentation, source control verification, and acceptance review are pending.

Developed as part of the Bar-Ilan University DevOps final project.