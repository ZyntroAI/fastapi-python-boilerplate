# FastAPI Python Boilerplate

A production-ready FastAPI boilerplate with authentication, PostgreSQL, Docker, and best practices built-in.

## 🚀 Quick Start

### Local Development
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env with your values

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload
### Docker

```
docker-compose up -d
```

## 📖 Documentation

- API Docs: [http://localhost:8000/docs](http://localhost:8000/docs)
- Alternative: [http://localhost:8000/redoc](http://localhost:8000/redoc)

## 🧪 Run Tests

```
pytest
```

```

---

## 📁 `app/` Directory

### `app/__init__.py`
```python
__version__ = "0.1.0"
```
