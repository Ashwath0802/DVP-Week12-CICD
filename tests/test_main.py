
import pytest
from app.main import app, students


@pytest.fixture
def client():
    app.config["TESTING"] = True
    students.clear()

    with app.test_client() as test_client:
        yield test_client


def test_home_endpoint(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json["message"] == "Student Management API is running"


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_get_students(client):
    response = client.get("/students")
    assert response.status_code == 200
    assert response.json == []


def test_add_student(client):
    response = client.post(
        "/students",
        json={"name": "Ashwath", "age": 22}
    )

    assert response.status_code == 201
    assert response.json["name"] == "Ashwath"
    assert response.json["age"] == 22


def test_invalid_student_name(client):
    response = client.post(
        "/students",
        json={"name": "", "age": 22}
    )

    assert response.status_code == 400


def test_invalid_student_age(client):
    response = client.post(
        "/students",
        json={"name": "Ashwath", "age": 150}
    )

    assert response.status_code == 400


def test_missing_json(client):
    response = client.post("/students")

    assert response.status_code == 400
