from database import db

class Book(db.Model):
    __tablename__ = 'books'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    available = db.Column(db.Boolean, default=True)
    borrower_id = db.Column(db.Integer, nullable=True) #sin FK
    
    # Relación con User - IMPORTANTE: lazy='select' evita problemas de carga
    #borrower = db.relationship('User', foreign_keys=[borrower_id], lazy='dynamic')
    
    def __repr__(self):
        return f'<Book {self.title}>'