from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from app import main


client = TestClient(main.app)


@pytest.fixture(autouse=True)
def reset_storage():
    with main.books_lock:
        main.books.clear()
        main.next_id = 1

    yield

    with main.books_lock:
        main.books.clear()
        main.next_id = 1


def test_healthz():
    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_get_empty_books():
    response = client.get("/books")

    assert response.status_code == 200
    assert response.json() == []


def test_create_book():
    # Arrange
    payload = {
        "title": "Docker Deep Dive",
        "author": "Nigel Poulton",
        "year": 2025,
        "read": True
    }

    # Act
    response = client.post("/books", json=payload)

    # Assert
    assert response.status_code == 201
    assert response.headers["Location"] == "/books/1"
    assert response.json() == {
        "id": 1,
        **payload
    }


def test_create_book_defaults():
    # Arrange
    payload = {
        "title": "Learning Python",
        "author": "Mark Lutz"
    }

    # Act
    response = client.post("/books", json=payload)

    # Assert
    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "title": "Learning Python",
        "author": "Mark Lutz",
        "year": None,
        "read": False
    }


def test_get_books():
    # Arrange
    first_book = {
        "title": "Docker Deep Dive",
        "author": "Nigel Poulton"
    }

    second_book = {
        "title": "Learning Python",
        "author": "Mark Lutz"
    }

    first_response = client.post("/books", json=first_book)
    second_response = client.post("/books", json=second_book)

    assert first_response.status_code == 201
    assert second_response.status_code == 201

    # Act
    response = client.get("/books")

    # Assert
    assert response.status_code == 200
    assert response.json() == [
        {
            "id": 1,
            **first_book,
            "year": None,
            "read": False
        },
        {
            "id": 2,
            **second_book,
            "year": None,
            "read": False
        }
    ]


def test_get_book_by_id():
    # Arrange
    payload = {
        "title": "Clean Code",
        "author": "Robert C. Martin",
        "year": 2008,
        "read": True
    }

    create_response = client.post("/books", json=payload)

    assert create_response.status_code == 201

    book_id = create_response.json()["id"]

    # Act
    response = client.get(f"/books/{book_id}")

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "id": book_id,
        **payload
    }


def test_update_book():
    # Arrange
    original_book = {
        "title": "Docker Deep Dive",
        "author": "Nigel Poulton",
        "year": 2025,
        "read": False
    }

    create_response = client.post("/books", json=original_book)

    assert create_response.status_code == 201

    book_id = create_response.json()["id"]

    updated_book = {
        "title": "Docker Deep Dive - Updated",
        "author": "Nigel Poulton",
        "year": 2026,
        "read": True
    }

    # Act
    response = client.put(
        f"/books/{book_id}",
        json=updated_book
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "id": book_id,
        **updated_book
    }

    get_response = client.get(f"/books/{book_id}")

    assert get_response.status_code == 200
    assert get_response.json() == response.json()


def test_delete_book():
    # Arrange
    payload = {
        "title": "Clean Code",
        "author": "Robert C. Martin"
    }

    create_response = client.post("/books", json=payload)

    assert create_response.status_code == 201

    book_id = create_response.json()["id"]

    # Act
    response = client.delete(f"/books/{book_id}")

    # Assert
    assert response.status_code == 204
    assert response.content == b""

    get_response = client.get(f"/books/{book_id}")

    assert get_response.status_code == 404

    list_response = client.get("/books")

    assert list_response.status_code == 200
    assert list_response.json() == []


def test_book_id_is_not_reused():
    # Arrange
    first_response = client.post(
        "/books",
        json={
            "title": "Linux",
            "author": "Author One"
        }
    )

    assert first_response.status_code == 201

    first_id = first_response.json()["id"]

    delete_response = client.delete(f"/books/{first_id}")

    assert delete_response.status_code == 204

    # Act
    second_response = client.post(
        "/books",
        json={
            "title": "Kubernetes",
            "author": "Author Two"
        }
    )

    # Assert
    assert second_response.status_code == 201

    second_id = second_response.json()["id"]

    assert second_id > first_id


@pytest.mark.parametrize("payload", [
    {"author": "Test Author"},
    {"title": "Test Book"},
    {"title": "", "author": "Test Author"},
    {"title": "Test Book", "author": ""},
    {"title": "A" * 201, "author": "Test Author"},
    {"title": "Test Book", "author": "A" * 101},
    {"title": "Test Book", "author": "Test Author", "year": -1},
    {
        "title": "Test Book",
        "author": "Test Author",
        "year": datetime.now().year + 1
    },
    {"title": "Test Book", "author": "Test Author", "year": "2025"},
    {"title": "Test Book", "author": "Test Author", "year": True},
    {"title": 123, "author": "Test Author"},
    {"title": "Test Book", "author": "Test Author", "read": "true"},
    {"title": "Test Book", "author": "Test Author", "read": 1}
])
def test_create_book_invalid_payload(payload):
    # Act
    response = client.post("/books", json=payload)

    # Assert
    assert response.status_code == 422
    assert "detail" in response.json()

    list_response = client.get("/books")

    assert list_response.status_code == 200
    assert list_response.json() == []


@pytest.mark.parametrize("method", ["GET", "PUT", "DELETE"])
def test_book_not_found(method):
    # Arrange
    book_id = 999

    payload = {
        "title": "Test Book",
        "author": "Test Author"
    }

    # Act
    if method == "PUT":
        response = client.request(
            method,
            f"/books/{book_id}",
            json=payload
        )
    else:
        response = client.request(
            method,
            f"/books/{book_id}"
        )

    # Assert
    assert response.status_code == 404
    assert response.json() == {
        "detail": f"no book with id {book_id}"
    }


def test_create_book_invalid_json():
    # Arrange
    payload = "This is not valid JSON"

    # Act
    response = client.post(
        "/books",
        content=payload,
        headers={"Content-Type": "application/json"}
    )

    # Assert
    assert response.status_code == 422
    assert "detail" in response.json()

    list_response = client.get("/books")

    assert list_response.status_code == 200
    assert list_response.json() == []


@pytest.mark.parametrize("payload", [
    {
        "title": "A",
        "author": "B",
        "year": 0
    },
    {
        "title": "A" * 200,
        "author": "B" * 100,
        "year": datetime.now().year
    }
])
def test_create_book_boundary_values(payload):
    # Act
    response = client.post("/books", json=payload)

    # Assert
    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        **payload,
        "read": False
    }


def test_create_book_ignores_client_id():
    # Arrange
    payload = {
        "id": 999,
        "title": "DevOps Handbook",
        "author": "Gene Kim"
    }

    # Act
    response = client.post("/books", json=payload)

    # Assert
    assert response.status_code == 201
    assert response.json()["id"] == 1
    assert response.headers["Location"] == "/books/1"


def test_update_book_full_replacement():
    # Arrange
    original_book = {
        "title": "Docker",
        "author": "Test Author",
        "year": 2025,
        "read": True
    }

    create_response = client.post("/books", json=original_book)

    assert create_response.status_code == 201

    book_id = create_response.json()["id"]

    updated_book = {
        "id": 999,
        "title": "Kubernetes",
        "author": "New Author"
    }

    # Act
    response = client.put(
        f"/books/{book_id}",
        json=updated_book
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "id": book_id,
        "title": "Kubernetes",
        "author": "New Author",
        "year": None,
        "read": False
    }

    get_response = client.get(f"/books/{book_id}")

    assert get_response.status_code == 200
    assert get_response.json() == response.json()


def test_update_book_invalid_payload():
    # Arrange
    original_book = {
        "title": "Linux",
        "author": "Test Author",
        "year": 2025,
        "read": True
    }

    create_response = client.post("/books", json=original_book)

    assert create_response.status_code == 201

    book_id = create_response.json()["id"]

    invalid_payload = {
        "title": "",
        "author": "New Author"
    }

    # Act
    response = client.put(
        f"/books/{book_id}",
        json=invalid_payload
    )

    # Assert
    assert response.status_code == 422
    assert "detail" in response.json()

    get_response = client.get(f"/books/{book_id}")

    assert get_response.status_code == 200
    assert get_response.json() == {
        "id": book_id,
        **original_book
    }


@pytest.mark.parametrize("method", ["GET", "PUT", "DELETE"])
def test_invalid_book_id(method):
    # Arrange
    payload = {
        "title": "Test Book",
        "author": "Test Author"
    }

    # Act
    if method == "PUT":
        response = client.request(
            method,
            "/books/hello",
            json=payload
        )
    else:
        response = client.request(
            method,
            "/books/hello"
        )

    # Assert
    assert response.status_code == 422
    assert "detail" in response.json()