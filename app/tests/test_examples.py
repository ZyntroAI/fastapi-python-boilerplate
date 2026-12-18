from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.db.base import Base
from app.db.session import get_db

TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


def setup_module():
    Base.metadata.create_all(bind=engine)


def teardown_module():
    Base.metadata.drop_all(bind=engine)


def test_create_example():
    response = client.post("/examples/", json={"name": "integration demo"})
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "integration demo"
    assert "id" in data


def test_list_examples():
    response = client.get("/examples/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_example_not_found():
    response = client.get("/examples/9999")
    assert response.status_code == 404
