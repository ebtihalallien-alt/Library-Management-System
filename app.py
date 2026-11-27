
from flask import Flask, request, jsonify
import sqlite3
import os

app = Flask(__name__)

# Database path can be configured by Kubernetes
DATABASE = os.environ.get(
    "DATABASE_PATH",
    "library.db"
)

# Initialize Database
def init_db():
    conn = sqlite3.connect(DATABASE)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            author TEXT NOT NULL,
            category TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

# Home
@app.route("/")
def home():
    return jsonify({
        "message": "Library Management System",
        "status": "Running"
    })

# Add Book
@app.route("/books", methods=["POST"])
def add_book():
    data = request.get_json()

    if not data or not all(
        data.get(field)
        for field in ["name", "author", "category"]
    ):
        return jsonify({"error": "All fields are required"}), 400

    conn = sqlite3.connect(DATABASE)

    conn.execute(
        "INSERT INTO books (name, author, category) VALUES (?, ?, ?)",
        (data["name"], data["author"], data["category"])
    )

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Book added successfully"
    }), 201

# View Books
@app.route("/books", methods=["GET"])
def view_books():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    books = conn.execute(
        "SELECT * FROM books"
    ).fetchall()

    conn.close()

    return jsonify([dict(book) for book in books])

# Search Book
@app.route("/books/search", methods=["GET"])
def search_book():
    name = request.args.get("name", "")

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    books = conn.execute(
        "SELECT * FROM books WHERE name LIKE ?",
        ("%" + name + "%",)
    ).fetchall()

    conn.close()

    return jsonify([dict(book) for book in books])

# Delete Book
@app.route("/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):
    conn = sqlite3.connect(DATABASE)

    cursor = conn.execute(
        "DELETE FROM books WHERE id = ?",
        (book_id,)
    )

    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        return jsonify({
            "message": "Book not found"
        }), 404

    return jsonify({
        "message": "Book deleted successfully"
    })

# Create Database
init_db()
