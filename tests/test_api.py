
# AI-assisted (ChatGPT), checked by me.

import pytest
import app as library_app
KEY = {"X-API-Key": "kalvi-dev-key"}
from loans import due_date, calculate_fine


@pytest.fixture
def client(tmp_path, monkeypatch):
    test_db = tmp_path / "test_library.db"
    monkeypatch.setattr(library_app, "DB_PATH", str(test_db))
    library_app.init_db()

    with library_app.app.test_client() as test_client:
        yield test_client


API_HEADERS = {"X-API-Key": "kalvi-dev-key"}

VALID_BOOK = {
    "title": "Test Book",
    "author": "Test Author",
    "category": "Fiction",
    "copies": 5
}


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "ok"


def test_get_all_books(client):
    response = client.get("/books")
    assert response.status_code == 200
    assert response.json["count"] == 10


def test_filter_books_by_category(client):
    response = client.get("/books?category=Tamil")
    assert response.status_code == 200
    assert response.json["count"] == 3


def test_search_books(client):
    response = client.get("/books?search=ponniyin")
    assert response.status_code == 200
    assert response.json["count"] == 1


def test_get_single_book(client):
    response = client.get("/books/1")
    assert response.status_code == 200
    assert response.json["title"] == "Ponniyin Selvan"


def test_missing_book(client):
    response = client.get("/books/999")
    assert response.status_code == 404


def test_create_book(client):
    response = client.post(
        "/books", json=VALID_BOOK, headers=API_HEADERS
    )
    assert response.status_code == 201
    assert response.json["title"] == "Test Book"


def test_create_book_without_api_key(client):
    response = client.post("/books", json=VALID_BOOK)
    assert response.status_code == 401


def test_create_book_with_invalid_data(client):
    invalid_book = {
        "title": "",
        "author": "Test Author",
        "category": "Invalid",
        "copies": -5
    }
    response = client.post(
        "/books", json=invalid_book, headers=API_HEADERS
    )
    assert response.status_code == 400


def test_create_book_without_json(client):
    response = client.post(
        "/books",
        data="not json",
        content_type="text/plain",
        headers=API_HEADERS
    )
    assert response.status_code == 400


def test_update_book(client):
    updated_book = {
        "title": "Updated Book",
        "author": "Updated Author",
        "category": "Science",
        "copies": 8
    }
    response = client.put(
        "/books/1", json=updated_book, headers=API_HEADERS
    )
    assert response.status_code == 200
    assert response.json["title"] == "Updated Book"


def test_delete_book(client):
    create_response = client.post(
        "/books", json=VALID_BOOK, headers=API_HEADERS
    )
    book_id = create_response.json["id"]

    response = client.delete(
        f"/books/{book_id}", headers=API_HEADERS
    )
    assert response.status_code == 204


def test_delete_book_with_loans(client):
    response = client.delete("/books/1", headers=API_HEADERS)
    assert response.status_code == 409


def test_unknown_route(client):
    response = client.get("/unknown")
    assert response.status_code == 404


def test_wrong_method(client):
    response = client.patch("/books")
    assert response.status_code == 405


# AI-assisted (ChatGPT), checked by me.

def test_borrow_book_success(client):
    response = client.post(
        "/loans",
        json={
            "book_id": 6,
            "member_id": 4,
            "borrowed_on": "2026-12-06"
        },
        headers=KEY
    )

    assert response.status_code == 201
    assert response.json["due_on"] == "2026-12-20"
    assert response.json["fine"] == 0


def test_borrow_book_no_copies(client):
    response = client.post(
        "/loans",
        json={
            "book_id": 7,
            "member_id": 4,
            "borrowed_on": "2026-12-06"
        },
        headers=KEY
    )

    assert response.status_code == 409
    assert response.json["error"] == "No copies available"


def test_return_book_success(client):
    response = client.post(
        "/loans/5/return",
        json={"returned_on": "2026-12-06"},
        headers=KEY
    )

    assert response.status_code == 200
    assert response.json["fine"] == 34


def test_member_summary(client):
    response = client.get(
        "/members/2/summary?today=2026-12-06"
    )

    assert response.status_code == 200
    assert response.json["active_loans"] == 1
    assert response.json["overdue_loans"] == 1
    assert response.json["total_fine"] == 10

# AI-assisted (ChatGPT), checked by me.

def test_return_book_twice(client):
    first = client.post(
        "/loans/5/return",
        json={"returned_on": "2026-12-06"},
        headers=KEY
    )
    assert first.status_code == 200

    second = client.post(
        "/loans/5/return",
        json={"returned_on": "2026-12-06"},
        headers=KEY
    )
    assert second.status_code == 409


def test_member_cannot_borrow_more_than_three_books(client):
    for book_id in [3, 5]:
        response = client.post(
            "/loans",
            json={
                "book_id": book_id,
                "member_id": 1,
                "borrowed_on": "2026-12-06"
            },
            headers=KEY
        )
        assert response.status_code == 201

    response = client.post(
        "/loans",
        json={
            "book_id": 9,
            "member_id": 1,
            "borrowed_on": "2026-12-06"
        },
        headers=KEY
    )
    assert response.status_code == 409