from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from flask_mail import Mail
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_migrate import Migrate


# Database connection manager
db = SQLAlchemy()

# Database migration manager
migrate = Migrate()

# Cross-Site Request Forgery protection
csrf = CSRFProtect()

# Email service
mail = Mail()

# Request rate limiting
# Memory storage is for local development only.
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[],
    storage_uri="memory://"
)