# services/policies/loan_policy.py
from typing import Protocol

class LoanPolicy(Protocol):
    def validate(self, book_id: int, user_id: int) -> bool: ...

# policies concretas
class BookAvailabilityPolicy(LoanPolicy):
    def __init__(self, loan_repo): self.loan_repo = loan_repo
    def validate(self, book_id: int, user_id: int) -> bool:
        return self.loan_repo.active_for_book(book_id) is None

class OneActiveLoanPerUserPolicy(LoanPolicy):
    def __init__(self, loan_repo): self.loan_repo = loan_repo
    def validate(self, book_id: int, user_id: int) -> bool:
        return len(self.loan_repo.active_for_user(user_id)) < 1
