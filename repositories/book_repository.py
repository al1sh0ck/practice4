from typing import List, Optional
from models import BookResponse

class BookRepository:
    def __init__(self):
        self.books = {}
        self._next_id = 1

    def save(self, title: str, author: str) -> BookResponse:
        book_id = self._next_id
        self._next_id += 1
        book = BookResponse(id=book_id, title=title, author=author, is_available=True)
        self.books[book_id] = book
        return book

    def get_all(self) -> List[BookResponse]:
        return list(self.books.values())

    def get_by_id(self, book_id: int) -> Optional[BookResponse]:
        return self.books.get(book_id)

    def update_availability(self, book_id: int, is_available: bool):
        if book_id in self.books:
            self.books[book_id].is_available = is_available