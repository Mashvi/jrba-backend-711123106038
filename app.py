
# AI-assisted (ChatGPT), checked by me.

import os
import sqlite3
from datetime import date
from contextlib import closing

from flask import Flask, request, jsonify
from werkzeug.exceptions import HTTPException

from loans import due_date, calculate_fine, can_borrow, member_summary

app = Flask(__name__)

DB_PATH = os.environ.get("LIBRARY_DB", "library.db")
API_KEY = os.environ.get("LIBRARY_API_KEY", "kalvi-dev-key")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def get_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def init_db():
    with closing(get_db()) as db:
        schema_path = os.path.join(BASE_DIR, "schema.sql")
        seed_path = os.path.join(BASE_DIR, "seed.sql")

        with open(schema_path, "r", encoding="utf-8") as file:
            db.executescript(file.read())

        with open(seed_path, "r", encoding="utf-8") as file:
            db.executescript(file.read())

        db.commit()


if not os.path.exists(DB_PATH):
    init_db()


def require_api_key():
    if request.headers.get("X-API-Key") != API_KEY:
        return jsonify({"error": "Invalid or missing API key"}), 401
    return None


@app.before_request
def protect_write_requests():
    if request.method in ("POST", "PUT", "DELETE"):
        return require_api_key()


@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Not found"}), 404


@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({"error": "Method not allowed"}), 405


@app.errorhandler(Exception)
def internal_error(error):
    if isinstance(error, HTTPException):
        return jsonify({"error": error.description}), error.code

    app.logger.exception("Unexpected server error")
    return jsonify({"error": "Internal server error"}), 500


def validate_book(data):
    errors = {}

    if not isinstance(data, dict):
        return {"body": "Request body must be a JSON object"}

    for field in ("title", "author"):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            errors[field] = "Must be non-empty text"
        elif len(value.strip()) > 200:
            errors[field] = "Must not exceed 200 characters"

    category = data.get("category")
    allowed_categories = ["Tamil", "Fiction", "Biography", "Science"]

    if not isinstance(category, str) or category not in allowed_categories:
        errors["category"] = "Must be Tamil, Fiction, Biography or Science"

    copies = data.get("copies")

    if type(copies) is not int or not 0 <= copies <= 50:
        errors["copies"] = "Must be a whole number from 0 to 50"

    return errors


def book_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "author": row["author"],
        "category": row["category"],
        "copies": row["copies"],
        "available": row["available"]
    }


def get_book_query():
    return """
        SELECT books.id, books.title, books.author,
               books.category, books.copies,
               books.copies - COUNT(loans.id) AS available
        FROM books
        LEFT JOIN loans
            ON books.id = loans.book_id
            AND loans.returned_on IS NULL
    """


def loan_to_dict(row):
    return {
        "id": row["id"],
        "book_id": row["book_id"],
        "member_id": row["member_id"],
        "borrowed_on": row["borrowed_on"],
        "due_on": row["due_on"],
        "returned_on": row["returned_on"],
        "fine": row["fine"]
    }


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


@app.route("/books", methods=["GET"])
def get_books():
    query = get_book_query()
    conditions = []
    params = []

    category = request.args.get("category")
    search = request.args.get("search")

    if category:
        conditions.append("LOWER(books.category) = LOWER(?)")
        params.append(category)

    if search:
        conditions.append("LOWER(books.title) LIKE LOWER(?)")
        params.append("%" + search + "%")

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += """
        GROUP BY books.id
        ORDER BY books.id
    """

    with closing(get_db()) as db:
        rows = db.execute(query, params).fetchall()

    books = [book_to_dict(row) for row in rows]

    return jsonify({"count": len(books), "books": books}), 200


@app.route("/books/<int:book_id>", methods=["GET"])
def get_single_book(book_id):
    query = get_book_query()
    query += " WHERE books.id = ? GROUP BY books.id"

    with closing(get_db()) as db:
        row = db.execute(query, (book_id,)).fetchone()

    if row is None:
        return jsonify({"error": "Book not found"}), 404

    return jsonify(book_to_dict(row)), 200


@app.route("/books", methods=["POST"])
def create_book():
    if not request.is_json:
        return jsonify({"error": "Request body must be JSON"}), 400

    data = request.get_json(silent=True)
    errors = validate_book(data)

    if errors:
        return jsonify({
            "error": "Validation failed",
            "details": errors
        }), 400

    with closing(get_db()) as db:
        cursor = db.execute(
            """
            INSERT INTO books (title, author, category, copies)
            VALUES (?, ?, ?, ?)
            """,
            (
                data["title"].strip(),
                data["author"].strip(),
                data["category"],
                data["copies"]
            )
        )

        db.commit()
        book_id = cursor.lastrowid

    return get_single_book(book_id)[0], 201


@app.route("/books/<int:book_id>", methods=["PUT"])
def update_book(book_id):
    if not request.is_json:
        return jsonify({"error": "Request body must be JSON"}), 400

    data = request.get_json(silent=True)
    errors = validate_book(data)

    if errors:
        return jsonify({
            "error": "Validation failed",
            "details": errors
        }), 400

    with closing(get_db()) as db:
        existing = db.execute(
            "SELECT id FROM books WHERE id = ?", (book_id,)
        ).fetchone()

        if existing is None:
            return jsonify({"error": "Book not found"}), 404

        db.execute(
            """
            UPDATE books
            SET title = ?, author = ?, category = ?, copies = ?
            WHERE id = ?
            """,
            (
                data["title"].strip(),
                data["author"].strip(),
                data["category"],
                data["copies"],
                book_id
            )
        )

        db.commit()

    response, status_code = get_single_book(book_id)
    return response, status_code


@app.route("/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):
    with closing(get_db()) as db:
        existing = db.execute(
            "SELECT id FROM books WHERE id = ?", (book_id,)
        ).fetchone()

        if existing is None:
            return jsonify({"error": "Book not found"}), 404

        loan = db.execute(
            "SELECT id FROM loans WHERE book_id = ? LIMIT 1",
            (book_id,)
        ).fetchone()

        if loan:
            return jsonify({
                "error": "Book cannot be deleted because it has loans"
            }), 409

        db.execute("DELETE FROM books WHERE id = ?", (book_id,))
        db.commit()

    return "", 204


# TASK 4: LOAN API ENDPOINTS

@app.route("/loans", methods=["POST"])
def borrow_book():
    if not request.is_json:
        return jsonify({"error": "Request body must be JSON"}), 400

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    book_id = data.get("book_id")
    member_id = data.get("member_id")

    if type(book_id) is not int or type(member_id) is not int:
        return jsonify({
            "error": "book_id and member_id must be integers"
        }), 400

    borrowed_on = data.get("borrowed_on", date.today().isoformat())

    if not isinstance(borrowed_on, str):
        return jsonify({"error": "borrowed_on must be a valid date"}), 400

    try:
        date.fromisoformat(borrowed_on)
    except ValueError:
        return jsonify({"error": "borrowed_on must be a valid date"}), 400

    with closing(get_db()) as db:
        member = db.execute(
            "SELECT id FROM members WHERE id = ?",
            (member_id,)
        ).fetchone()

        if member is None:
            return jsonify({"error": "Member not found"}), 404

        book = db.execute(
            "SELECT id, copies FROM books WHERE id = ?",
            (book_id,)
        ).fetchone()

        if book is None:
            return jsonify({"error": "Book not found"}), 404

        active_for_book = db.execute(
            """
            SELECT COUNT(*) AS total
            FROM loans
            WHERE book_id = ? AND returned_on IS NULL
            """,
            (book_id,)
        ).fetchone()["total"]

        if book["copies"] - active_for_book <= 0:
            return jsonify({"error": "No copies available"}), 409

        active_for_member = db.execute(
            """
            SELECT COUNT(*) AS total
            FROM loans
            WHERE member_id = ? AND returned_on IS NULL
            """,
            (member_id,)
        ).fetchone()["total"]

        if not can_borrow(active_for_member):
            return jsonify({
                "error": "Member already has 3 books on loan"
            }), 409

        calculated_due_date = due_date(borrowed_on)

        cursor = db.execute(
            """
            INSERT INTO loans
                (book_id, member_id, borrowed_on, due_on, fine)
            VALUES (?, ?, ?, ?, 0)
            """,
            (book_id, member_id, borrowed_on, calculated_due_date)
        )

        db.commit()

        loan = db.execute(
            "SELECT * FROM loans WHERE id = ?",
            (cursor.lastrowid,)
        ).fetchone()

    return jsonify(loan_to_dict(loan)), 201


@app.route("/loans/<int:loan_id>/return", methods=["POST"])
def return_book(loan_id):
    if not request.is_json:
        return jsonify({"error": "Request body must be JSON"}), 400

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    returned_on = data.get("returned_on", date.today().isoformat())

    if not isinstance(returned_on, str):
        return jsonify({"error": "returned_on must be a valid date"}), 400

    try:
        date.fromisoformat(returned_on)
    except ValueError:
        return jsonify({"error": "returned_on must be a valid date"}), 400

    with closing(get_db()) as db:
        loan = db.execute(
            "SELECT * FROM loans WHERE id = ?",
            (loan_id,)
        ).fetchone()

        if loan is None:
            return jsonify({"error": "Loan not found"}), 404

        if loan["returned_on"] is not None:
            return jsonify({"error": "Loan already returned"}), 409

        fine = calculate_fine(loan["due_on"], returned_on)

        db.execute(
            """
            UPDATE loans
            SET returned_on = ?, fine = ?
            WHERE id = ?
            """,
            (returned_on, fine, loan_id)
        )

        db.commit()

        updated_loan = db.execute(
            "SELECT * FROM loans WHERE id = ?",
            (loan_id,)
        ).fetchone()

    return jsonify(loan_to_dict(updated_loan)), 200


@app.route("/members/<int:member_id>/summary", methods=["GET"])
def get_member_summary(member_id):
    today = request.args.get("today", date.today().isoformat())

    try:
        date.fromisoformat(today)
    except ValueError:
        return jsonify({"error": "today must be a valid date"}), 400

    with closing(get_db()) as db:
        member = db.execute(
            "SELECT id, name FROM members WHERE id = ?",
            (member_id,)
        ).fetchone()

        if member is None:
            return jsonify({"error": "Member not found"}), 404

        rows = db.execute(
            """
            SELECT due_on, returned_on, fine
            FROM loans
            WHERE member_id = ?
            """,
            (member_id,)
        ).fetchall()

        loan_records = [dict(row) for row in rows]
        summary = member_summary(loan_records, today)

    return jsonify({
        "member_id": member["id"],
        "name": member["name"],
        "active_loans": summary["active_loans"],
        "overdue_loans": summary["overdue_loans"],
        "total_fine": summary["total_fine"]
    }), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
