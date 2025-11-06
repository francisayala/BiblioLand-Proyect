from flask import Blueprint, render_template, request, redirect, url_for, current_app, flash
from flask_login import login_required, current_user  
from models.book import Book
from models.user import User
from security.extensions import limiter  

book_bp = Blueprint('books', __name__, template_folder='../templates')

@book_bp.route('/')
@login_required  
def list_books():
    books = Book.query.all()
    users = User.query.all()
    return render_template('books.html', books=books, users=users)

@book_bp.route('/add', methods=['POST'])
@login_required  # NUEVO
@limiter.limit("10 per minute")  # NUEVO: Limita creación de libros
def add_book():
    facade = current_app.config["FACADE"]
    facade.add_book(request.form['title'].strip(), request.form['author'].strip())
    flash('Libro agregado exitosamente', 'success')
    return redirect(url_for('books.list_books'))

@book_bp.route('/borrow/<int:book_id>', methods=['POST'])
@login_required  # NUEVO
@limiter.limit("20 per minute")  # NUEVO
def borrow(book_id):
    facade = current_app.config["FACADE"]
    user_id = int(request.form.get('user_id', 0))
    ok = facade.borrow_book(book_id, user_id)
    if not ok:
        flash("No se pudo prestar: revisa disponibilidad y usuario.", 'warning')
    else:
        flash('Libro prestado exitosamente', 'success')
    return redirect(url_for('books.list_books'))

@book_bp.route('/return/<int:book_id>', methods=['POST'])
@login_required  # NUEVO
@limiter.limit("20 per minute")  # NUEVO
def return_(book_id):
    facade = current_app.config["FACADE"]
    user_id = int(request.form.get('user_id', 0))
    ok = facade.return_book(book_id, user_id)
    if not ok:
        flash("Solo puede devolverlo quien lo tomó.", 'warning')
    else:
        flash('Libro devuelto exitosamente', 'success')
    return redirect(url_for('books.list_books'))
