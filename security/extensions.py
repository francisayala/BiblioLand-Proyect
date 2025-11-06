from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_bcrypt import Bcrypt

# Flask-Login: Gestión de sesiones de usuario
login_manager = LoginManager()
login_manager.login_view = 'auth.login'  # Redirige aquí si no autenticado
login_manager.login_message = 'Por favor inicia sesión para acceder a esta página.'
login_manager.login_message_category = 'warning'

# Flask-WTF CSRF: Protección contra Cross-Site Request Forgery
csrf = CSRFProtect()

# Flask-Limiter: Rate limiting contra DDoS y abuso
limiter = Limiter(
    key_func=get_remote_address,  # Limita por IP
    default_limits=["200 per day", "50 per hour"],  # Límites globales
    storage_uri="memory://"  # Usa Redis en producción
)

# Flask-Bcrypt: Hashing de contraseñas
bcrypt = Bcrypt()

@login_manager.user_loader
def load_user(user_id):
    """Callback requerido por Flask-Login para cargar usuario por ID."""
    from models.admin_user import AdminUser
    return AdminUser.query.get(int(user_id))
