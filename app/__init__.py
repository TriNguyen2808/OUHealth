from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from config import Config
from flask_mail import Mail

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
mail = Mail()  # Khởi tạo đối tượng Mail

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)


    mail.init_app(app)  # Khởi tạo Flask-Mail với ứng dụng Flask
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # Set up login configuration
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'

    # Import models
    from app.models.user import User
    from app.models.appointment import Appointment

    # User loader for Flask-Login
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register blueprints
    from app.controllers.auth import auth_bp
    from app.controllers.main import main_bp
    from app.controllers.appointment import appointment_bp
    from app.controllers.admin import admin_bp
    from app.controllers.nurse import nurse_bp
    from app.controllers.doctor import doctor_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(appointment_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(nurse_bp)
    app.register_blueprint(doctor_bp)

    return app