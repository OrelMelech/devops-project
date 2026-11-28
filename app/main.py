from fastapi import FastAPI, Response, HTTPException
from pydantic import BaseModel, Field, ConfigDict, field_validator
from datetime import datetime
from threading import Lock

app = FastAPI()

books = {}
next_id = 1
books_lock = Lock()


class BookCreate(BaseModel):
    model_config = ConfigDict(strict=True)

    title: str = Field(min_length=1, max_length=200)
    author: str = Field(min_length=1, max_length=100)
    year: int | None = Field(default=None, ge=0)
    read: bool = False

    @field_validator("year")
    @classmethod
    def validate_year(cls, value):
        if value is not None and value > datetime.now().year:
            raise ValueError("Year cannot be in the future")

        return value


@app.get("/healthz")
def health_check():
    return {"status": "ok"}


@app.post("/books", status_code=201)
def create_book(book: BookCreate, response: Response):
    global next_id

    with books_lock:
        book_id = next_id
        next_id += 1
        books[book_id] = book

    response.headers["Location"] = f"/books/{book_id}"

    return {"id": book_id, **book.model_dump()}


@app.get("/books")
def get_books():
    with books_lock:
        return [
            {"id": book_id, **book.model_dump()}
            for book_id, book in books.items()
        ]


@app.get("/books/{book_id}")
def get_book(book_id: int):
    with books_lock:
        book = books.get(book_id)

    if book is None:
        raise HTTPException(
            status_code=404,
            detail=f"no book with id {book_id}"
        )

    return {"id": book_id, **book.model_dump()}


@app.put("/books/{book_id}")
def update_book(book_id: int, book: BookCreate):
    with books_lock:
        existing_book = books.get(book_id)

        if existing_book is None:
            raise HTTPException(
                status_code=404,
                detail=f"no book with id {book_id}"
            )

        books[book_id] = book

    return {"id": book_id, **book.model_dump()}


@app.delete("/books/{book_id}", status_code=204)
def delete_book(book_id: int):
    with books_lock:
        if book_id not in books:
            raise HTTPException(
                status_code=404,
                detail=f"no book with id {book_id}"
            )

        del books[book_id]

    return Response(status_code=204)