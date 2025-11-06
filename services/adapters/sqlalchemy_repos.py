from database import db
from models import Book
from models import User
from models import Loan
from services.ports.repositories import BookRepository, UserRepository, LoanRepository

class SA_BookRepo(BookRepository):
    def get(self, book_id: int): return db.session.get(Book, book_id)
    def add(self, title: str, author: str):
        b = Book(title=title, author=author); db.session.add(b); db.session.commit(); return b.id

class SA_UserRepo(UserRepository):
    def get(self, user_id: int): return db.session.get(User, user_id)
    def find_by_name(self, name: str): return User.query.filter_by(name=name).first()

class SA_LoanRepo(LoanRepository):
    def get(self, loan_id: int): return db.session.get(Loan, loan_id)
    def active_for_book(self, book_id: int): return Loan.query.filter_by(book_id=book_id, returned_at=None).first()
    def active_for_user(self, user_id: int): return Loan.query.filter_by(user_id=user_id, returned_at=None).all()
    def create(self, book_id: int, user_id: int):
        l = Loan(book_id=book_id, user_id=user_id); db.session.add(l); db.session.commit(); return l.id
    def close(self, book_id: int, user_id: int):
        l = Loan.query.filter_by(book_id=book_id, user_id=user_id, returned_at=None).first()
        if not l: return False
        l.returned_at = db.func.now(); db.session.commit(); return True
    
    def create(self, book_id: int, user_id: int):
        from models.book import Book
        l = Loan(book_id=book_id, user_id=user_id)
        db.session.add(l)
        # Actualiza disponibilidad
        book = db.session.get(Book, book_id)
        if book:
            book.available = False
            book.borrower_id = user_id
        db.session.commit()
        return l.id
    
    def close(self, book_id: int, user_id: int):
        from models.book import Book
        l = Loan.query.filter_by(book_id=book_id, user_id=user_id, returned_at=None).first()
        if not l:
            return False
        l.returned_at = db.func.now()
        # Restaura disponibilidad
        book = db.session.get(Book, book_id)
        if book:
            book.available = True
            book.borrower_id = None
        db.session.commit()
        return True