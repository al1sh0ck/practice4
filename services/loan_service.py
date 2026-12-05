from fastapi import HTTPException, status
from models import LoanResponse
from repositories.loan_repository import LoanRepository
from repositories.user_repository import UserRepository
from repositories.book_repository import BookRepository

class LoanService:
    def __init__(
        self,
        loan_repository: LoanRepository,
        user_repository: UserRepository,
        book_repository: BookRepository
    ):
        self.loan_repository = loan_repository
        self.user_repository = user_repository
        self.book_repository = book_repository

    def create_loan(self, user_id: int, book_id: int) -> LoanResponse:
        user = self.user_repository.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with ID {user_id} not found."
            )

        book = self.book_repository.get_by_id(book_id)
        if not book:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Book with ID {book_id} not found."
            )

        if not book.is_available:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Book with ID {book_id} is already borrowed."
            )

        self.book_repository.update_availability(book_id, False)
        loan = self.loan_repository.save(user_id, book_id)
        return loan