from database import db
from flask_login import UserMixin
from flask_bcrypt import generate_password_hash, check_password_hash

class AdminUser(UserMixin, db.Model):
    """Usuario administrador con autenticación.
    
    Implementa UserMixin de Flask-Login para gestión de sesiones.
    Las contraseñas se almacenan hasheadas con bcrypt (nunca en texto plano).
    """
    __tablename__ = 'admin_users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='librarian')  # 'admin' o 'librarian'
    is_active = db.Column(db.Boolean, default=True)
    
    def set_password(self, password: str):
        """Hashea y almacena la contraseña de forma segura."""
        self.password_hash = generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password: str) -> bool:
        """Verifica la contraseña contra el hash almacenado."""
        return check_password_hash(self.password_hash, password)
    
    def has_role(self, role: str) -> bool:
        """Verifica si el usuario tiene un rol específico."""
        return self.role == role
    
    def __repr__(self):
        return f'<AdminUser {self.username}>'