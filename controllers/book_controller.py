from fastapi import APIRouter, status
from typing import List
from models import BookCreate, BookResponse
from services.book_service import BookService
from dependencies import book_repository

router = APIRouter(prefix="/books", tags=["Books"])
book_service = BookService(book_repository)

@router.post("", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
def create_book(book_data: BookCreate):
    return book_service.create_book(book_data.title, book_data.author)

@router.get("", response_model=List[BookResponse], status_code=status.HTTP_200_OK)
def get_books():
    return book_service.get_books()