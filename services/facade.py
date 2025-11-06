from typing import List
from services.ports.repositories import BookRepository, UserRepository, LoanRepository
from services.policies.loan_policy import LoanPolicy
from services.events import events  

class LibraryFacade:
    def __init__(self, books: BookRepository, users: UserRepository,
                loans: LoanRepository, policies: List[LoanPolicy]) -> None:
        self.books = books
        self.users = users
        self.loans = loans
        self.policies = policies

    def add_book(self, title: str, author: str) -> int:
        book_id = self.books.add(title, author)
        events.publish("BookCreated", {"book_id": book_id, "title": title})
        return book_id

    def borrow_book(self, book_id: int, user_id: int) -> bool:
        if not self.users.get(user_id) or not self.books.get(book_id):
            return False
        if not all(p.validate(book_id, user_id) for p in self.policies):
            return False
        self.loans.create(book_id, user_id)
        
        events.publish("BookBorrowed", {"book_id": book_id, "user_id": user_id})
        return True

    def return_book(self, book_id: int, user_id: int) -> bool:
        ok = self.loans.close(book_id, user_id)
        if ok:
            events.publish("BookReturned", {"book_id": book_id, "user_id": user_id})
        return ok
