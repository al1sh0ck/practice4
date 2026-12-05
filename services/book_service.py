from typing import List
from models import BookResponse
from repositories.book_repository import BookRepository
import time
class BookService:
    def __init__(self, book_repository: BookRepository):
        self.book_repository = book_repository

    def create_book(self, title: str, author: str) -> BookResponse:
        time.sleep(0.03)
        return self.book_repository.save(title, author)


    def get_books(self) -> List[BookResponse]:
        time.sleep(0.03)
        return self.book_repository.get_all()