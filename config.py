from os import getenv
class Config:
    SECRET_KEY = getenv('SECRET_KEY', 'dev-secret-change-me')
    SQLALCHEMY_DATABASE_URI = getenv('DATABASE_URL', 'sqlite:///eduquest_dev.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Enable foreign key constraints for SQLite
    SQLALCHEMY_ENGINE_OPTIONS = {
        'connect_args': {'check_same_thread': False},
        'pool_pre_ping': True
    }
