# Catalog API — FastAPI + SQLite

A REST API for managing a small product catalog. Built with FastAPI, SQLAlchemy, and SQLite.

## Features
- Create, read, update, and delete products
- Search products by name
- Filter products by category
- Input validation with Pydantic
- Automatic interactive API documentation
- SQLite persistence

## Requirements
- Python 3.10+

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open:
- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Example requests

Create a product:

```bash
curl -X POST http://127.0.0.1:8000/products \
  -H "Content-Type: application/json" \
  -d '{"name":"Mechanical Keyboard","category":"Accessories","price":79.99,"stock":12}'
```

List products:

```bash
curl "http://127.0.0.1:8000/products?search=keyboard"
```

Update a product:

```bash
curl -X PATCH http://127.0.0.1:8000/products/1 \
  -H "Content-Type: application/json" \
  -d '{"stock":8}'
```

Delete a product:

```bash
curl -X DELETE http://127.0.0.1:8000/products/1
```

## Project structure
```text
catalog_api/
├── app/
│   ├── __init__.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   └── schemas.py
├── requirements.txt
└── .gitignore
```

## Possible improvements
Add authentication, pagination, migrations with Alembic, automated tests, and Docker support.
