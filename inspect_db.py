from app import app
from extensions import db
from models.user import User
from sqlalchemy import inspect
import os

with app.app_context():
    print('CWD=', os.getcwd())
    print('APP_ROOT=', app.root_path)
    print('DB_URL=', app.config.get('SQLALCHEMY_DATABASE_URI'))
    insp = inspect(db.engine)
    print('TABLES=', insp.get_table_names())
    print('USERS=', [(u.email, u.role) for u in User.query.all()])
