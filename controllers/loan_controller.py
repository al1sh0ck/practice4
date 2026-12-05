from fastapi import APIRouter, status
from typing import List
from models import LoanCreate, LoanResponse
from services.loan_service import LoanService
from dependencies import loan_repository, user_repository, book_repository

router = APIRouter(prefix="/loans", tags=["Loans"])
loan_service = LoanService(loan_repository, user_repository, book_repository)

@router.post("", response_model=LoanResponse, status_code=status.HTTP_201_CREATED)
def create_loan(loan_data: LoanCreate):
    return loan_service.create_loan(loan_data.user_id, loan_data.book_id)