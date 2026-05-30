# FAQ Management System

A simple DevOps course project demonstrating **containerization** and **Continuous Integration**.

**Tech Stack:** Python · FastAPI · SQLite · Docker · Docker Compose · GitHub Actions · Pytest

---

## Project Structure

```
faq-management-system/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app entry point
│   ├── database.py      # SQLite connection and init
│   ├── schemas.py       # Pydantic request/response models
│   └── routers/
│       ├── __init__.py
│       └── faqs.py      # All FAQ endpoints
├── tests/
│   ├── __init__.py
│   └── test_faqs.py     # Pytest test suite
├── .github/
│   └── workflows/
│       └── ci.yml       # GitHub Actions CI pipeline
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

---

## API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/` | No | Project info |
| GET | `/health` | No | Health check |
| GET | `/faqs` | No | List all FAQs |
| GET | `/faqs?category=Tools` | No | Filter by category |
| GET | `/faqs/categories` | No | List categories |
| GET | `/faqs/{id}` | No | Get one FAQ |
| POST | `/faqs` | Admin key | Create FAQ |
| PUT | `/faqs/{id}` | Admin key | Update FAQ |
| DELETE | `/faqs/{id}` | Admin key | Delete FAQ |

Admin endpoints require the header: `x-api-key: admin123`

---

## Running Locally

### Option 1 — Docker Compose (recommended)

```bash
# Clone the repo
git clone https://github.com/your-username/faq-management-system.git
cd faq-management-system

# Start the app
docker compose up --build

# API is live at http://localhost:8000
# Swagger docs at http://localhost:8000/docs
```

### Option 2 — Run without Docker

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

---

## Running Tests

```bash
pip install -r requirements.txt -r requirements-dev.txt
pytest tests/ -v
```

---

## Example Requests

```bash
# View all FAQs
curl http://localhost:8000/faqs

# Get one FAQ
curl http://localhost:8000/faqs/1

# Create a FAQ (admin)
curl -X POST http://localhost:8000/faqs \
  -H "x-api-key: admin123" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is CI/CD?", "answer": "Continuous Integration and Delivery.", "category": "DevOps"}'

# Update a FAQ (admin)
curl -X PUT http://localhost:8000/faqs/1 \
  -H "x-api-key: admin123" \
  -H "Content-Type: application/json" \
  -d '{"answer": "Updated answer here."}'

# Delete a FAQ (admin)
curl -X DELETE http://localhost:8000/faqs/4 \
  -H "x-api-key: admin123"
```

---

## CI/CD Pipeline

Every `git push` to `main` runs the GitHub Actions pipeline:

1. **Install** — installs Python dependencies
2. **Test** — runs all pytest tests
3. **Build** — builds the Docker image and verifies the container starts
