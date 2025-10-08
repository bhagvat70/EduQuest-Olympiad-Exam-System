from extensions import db
from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model, UserMixin):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="student")  # superadmin / general_admin / school / student
    is_approved = db.Column(db.Boolean, default=False)  # For approval workflow
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    student_profile = db.relationship("Student", backref="user", uselist=False, lazy=True)
    school_profile = db.relationship("School", backref="user", uselist=False, lazy=True)
    general_admin_profile = db.relationship("GeneralAdmin", backref="user", uselist=False, lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def is_superadmin(self):
        return self.role == 'superadmin'

    def is_general_admin(self):
        return self.role == 'general_admin' and self.is_approved

    def is_school(self):
        return self.role == 'school' and self.is_approved

    def is_student(self):
        return self.role == 'student'

    def __repr__(self):
        return f"<User {self.username} ({self.role}) - Approved: {self.is_approved}>"
