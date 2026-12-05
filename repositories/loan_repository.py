from typing import List
from models import LoanResponse

class LoanRepository:
    def __init__(self):
        self.loans = {}
        self._next_id = 1

    def save(self, user_id: int, book_id: int) -> LoanResponse:
        loan_id = self._next_id
        self._next_id += 1
        loan = LoanResponse(id=loan_id, user_id=user_id, book_id=book_id)
        self.loans[loan_id] = loan
        return loan

    def get_all(self) -> List[LoanResponse]:
        return list(self.loans.values())