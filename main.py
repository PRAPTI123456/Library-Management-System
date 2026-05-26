from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from database import get_connection
from schemas import BookCreate, BookUpdate
from psycopg2.extras import RealDictCursor

app = FastAPI(title="Library Management System")


# ── ROOT — shows all books as a nice HTML page ─────────
@app.get("/", response_class=HTMLResponse)
def home():
    conn = get_connection()
    cur  = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cur.execute("SELECT * FROM books ORDER BY id")
        books = cur.fetchall()
    finally:
        cur.close()
        conn.close()

    # Build HTML table rows
    rows = ""
    for b in books:
        rows += f"""
        <tr>
            <td>{b['id']}</td>
            <td>{b['title']}</td>
            <td>{b['author']}</td>
            <td>{b['genre'] or '-'}</td>
            <td>₹{b['price'] or '-'}</td>
            <td>{b['year'] or '-'}</td>
        </tr>
        """

    if not rows:
        rows = "<tr><td colspan='6' style='text-align:center;color:#888;'>No books found. Add one via /docs</td></tr>"

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Library Management System</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                background: #f4f6f8;
                padding: 40px;
            }}
            h1 {{
                color: #2c3e50;
            }}
            p {{
                color: #555;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                background: white;
                border-radius: 8px;
                overflow: hidden;
                box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            }}
            th {{
                background: #2c3e50;
                color: white;
                padding: 12px 16px;
                text-align: left;
            }}
            td {{
                padding: 12px 16px;
                border-bottom: 1px solid #eee;
                color: #333;
            }}
            tr:last-child td {{
                border-bottom: none;
            }}
            tr:hover td {{
                background: #f0f4ff;
            }}
            .badge {{
                display: inline-block;
                background: #2980b9;
                color: white;
                padding: 4px 10px;
                border-radius: 12px;
                font-size: 13px;
                margin-bottom: 20px;
                text-decoration: none;
            }}
        </style>
    </head>
    <body>
        <h1>📚 Library Management System</h1>
        <p>All books currently in the database:</p>
        <a class="badge" href="/docs">⚙️ Open API Docs (Add / Edit / Delete)</a>
        <br/><br/>
        <table>
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Title</th>
                    <th>Author</th>
                    <th>Genre</th>
                    <th>Price</th>
                    <th>Year</th>
                </tr>
            </thead>
            <tbody>
                {rows}
            </tbody>
        </table>
    </body>
    </html>
    """
    return HTMLResponse(content=html)


# ── 1. ADD a new book ──────────────────────────────────
@app.post("/books", status_code=201)
def add_book(book: BookCreate):
    conn = get_connection()
    cur  = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cur.execute(
            """
            INSERT INTO books (title, author, genre, price, year)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING *
            """,
            (book.title, book.author, book.genre, book.price, book.year)
        )
        new_book = cur.fetchone()
        conn.commit()
        return new_book
    finally:
        cur.close()
        conn.close()


# ── 2. VIEW all books ──────────────────────────────────
@app.get("/books")
def get_all_books():
    conn = get_connection()
    cur  = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cur.execute("SELECT * FROM books ORDER BY id")
        return cur.fetchall()
    finally:
        cur.close()
        conn.close()


# ── 3. VIEW a single book by ID ────────────────────────
@app.get("/books/{book_id}")
def get_book(book_id: int):
    conn = get_connection()
    cur  = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cur.execute("SELECT * FROM books WHERE id = %s", (book_id,))
        book = cur.fetchone()
        if not book:
            raise HTTPException(status_code=404, detail="Book not found")
        return book
    finally:
        cur.close()
        conn.close()


# ── 4. UPDATE a book ───────────────────────────────────
@app.put("/books/{book_id}")
def update_book(book_id: int, updated: BookUpdate):
    fields = {k: v for k, v in updated.dict().items() if v is not None}
    if not fields:
        raise HTTPException(status_code=400, detail="No fields provided to update")

    set_clause = ", ".join(f"{key} = %s" for key in fields)
    values     = list(fields.values()) + [book_id]

    conn = get_connection()
    cur  = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cur.execute(
            f"UPDATE books SET {set_clause} WHERE id = %s RETURNING *",
            values
        )
        updated_book = cur.fetchone()
        if not updated_book:
            raise HTTPException(status_code=404, detail="Book not found")
        conn.commit()
        return updated_book
    finally:
        cur.close()
        conn.close()


# ── 5. DELETE a book ───────────────────────────────────
@app.delete("/books/{book_id}")
def delete_book(book_id: int):
    conn = get_connection()
    cur  = conn.cursor(cursor_factory=RealDictCursor)
    try:
        cur.execute("DELETE FROM books WHERE id = %s RETURNING id", (book_id,))
        deleted = cur.fetchone()
        if not deleted:
            raise HTTPException(status_code=404, detail="Book not found")
        conn.commit()
        return {"message": f"Book with id {book_id} deleted successfully"}
    finally:
        cur.close()
        conn.close()