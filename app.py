from flask import Flask, render_template
from config import Config
from extensions import db, migrate, login_manager, csrf
from models.user import User  # Needed for login_manager

# Import Blueprints
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.school import school_bp
from routes.student import student_bp
from routes.payment import payment_bp
from routes.superadmin import superadmin_bp
from routes.general_admin import general_admin_bp
from routes.notifications import notifications_bp

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = app.config.get("SECRET_KEY", "supersecretkey")

# Initialize extensions with app
db.init_app(app)
migrate.init_app(app, db)
login_manager.init_app(app)
csrf.init_app(app)

# Enable foreign key constraints for SQLite
with app.app_context():
    from sqlalchemy import event
    from sqlalchemy.engine import Engine
    @event.listens_for(Engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

# Tables are created via Alembic migrations
# Run: flask db upgrade

# User loader for Flask-Login
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Register Blueprints
app.register_blueprint(auth_bp)      # /auth/*
app.register_blueprint(admin_bp)     # /admin/*
app.register_blueprint(school_bp)    # /school/*
app.register_blueprint(student_bp)   # /student/*
app.register_blueprint(payment_bp)   # /payment/*
app.register_blueprint(superadmin_bp)  # /superadmin/*
app.register_blueprint(general_admin_bp)  # /general_admin/*
app.register_blueprint(notifications_bp)  # /notifications/*

# Home route (Landing Page)
@app.route('/')
def home():
    return render_template("base.html")

# Optional error handlers
@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template("500.html"), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)

