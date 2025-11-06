from database import db
from datetime import datetime

class Loan(db.Model):
    __tablename__ = 'loans'
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, nullable=False)  # Sin FK
    user_id = db.Column(db.Integer, nullable=False)  # Sin FK
    borrowed_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    returned_at = db.Column(db.DateTime, nullable=True)
    
    def __repr__(self):
        return f'<Loan book={self.book_id} user={self.user_id}>'
