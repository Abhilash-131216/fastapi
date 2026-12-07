from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel


books = [
    {
        "id": 1,
        "title": "the alchemist",
        "author": "paulo coelho",
        "publish_date": "1988-01-01",
    },
    {
        "id": 2,
        "title": "the power of now",
        "author": "Eckhart Tolle",
        "publish_date": "1997-02-01",
    },
    {
        "id": 3,
        "title": "the 7 habits of highly effective people",
        "author": "Stephen R. Covey",
        "publish_date": "1989-08-15",
    },
    {
        "id": 4,
        "title": "the art of war",
        "author": "Sun Tzu",
        "publish_date": "500 BC",
    },
]

app = FastAPI()


@app.get("/")
def read_root():
    return {"message": "Books API. Visit /books or /docs."}


@app.get("/books")
def get_books():
    return books

@app.get("/books/{book_id}")
def get_book(book_id: int):
    for book in books:
        if book["id"] == book_id:
            return book


    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    

class student(BaseModel):
    name: str
    age: int
    roll_no: int


@app.post("/create_student")
def create_student(student: student):
    return {
        "name": student.name,
        "age": student.age,
        "roll_no": student.roll_no
    }


class Book(BaseModel):
    id: int
    title: str
    author: str
    publish_date: str


@app.post("/books")
def create_book(book: Book):
    new_book = book.model_dump()
    books.append(new_book)
    return new_book


@app.put("/books/{book_id}")
def update_book(book_id: int, book: Book):
    for i, existing_book in enumerate(books):
        if existing_book["id"] == book_id:
            updated_book = book.model_dump()
            updated_book["id"] = book_id
            books[i] = updated_book
            return books[i]
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")


@app.delete("/books/{book_id}")
def delete_book(book_id: int):
    for i, book in enumerate(books):
        if book["id"] == book_id:
            deleted_book = books.pop(i)
            return {"message": "Book deleted successfully", "book": deleted_book}

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
