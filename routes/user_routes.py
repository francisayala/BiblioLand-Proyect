# routes/user_routes.py
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models.user import User
from models.loan import Loan
from database import db
from security.extensions import limiter

user_bp = Blueprint('users', __name__, template_folder='../templates')

@user_bp.route('/')
@login_required
def list_users():
    users = User.query.all()
    return render_template('users.html', users=users)

@user_bp.route('/add', methods=['POST'])
@login_required
@limiter.limit("10 per minute")
def add_user():
    name = request.form.get('name', '').strip()
    if not name:
        flash('Nombre requerido', 'warning')
        return redirect(url_for('users.list_users'))
    u = User(name=name)
    db.session.add(u)
    db.session.commit()
    flash('Usuario creado exitosamente', 'success')
    return redirect(url_for('users.list_users'))

@user_bp.route('/delete/<int:user_id>', methods=['POST'])
@login_required
def delete_user(user_id):
    # Solo admins pueden eliminar usuarios
    if not current_user.has_role('admin'):
        flash('No tienes permisos para eliminar usuarios', 'danger')
        return redirect(url_for('users.list_users'))
    
    u = User.query.get_or_404(user_id)
    
    # Verificar solo préstamos activos (sin devolver)
    activos = Loan.query.filter_by(user_id=user_id, returned_at=None).count()
    
    if activos > 0:
        flash(f"No se puede eliminar a {u.name}: tiene {activos} préstamo(s) activo(s).", 'warning')
        return redirect(url_for('users.list_users'))
    
    # Permitir eliminar aunque tenga historial de préstamos devueltos
    db.session.delete(u)
    db.session.commit()
    flash(f"Usuario '{u.name}' eliminado exitosamente.", 'success')
    return redirect(url_for('users.list_users'))
