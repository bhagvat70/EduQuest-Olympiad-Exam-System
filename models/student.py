from extensions import db
from datetime import datetime


class Student(db.Model):
    __tablename__ = 'students'

    id = db.Column(db.Integer, primary_key=True)

    full_name = db.Column(db.String(100), nullable=False)
    class_name = db.Column(db.String(20), nullable=False)
    phone = db.Column(db.String(15), nullable=True)
    city = db.Column(db.String(50), nullable=True)
    pin = db.Column(db.String(10), nullable=True)

    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    school_id = db.Column(db.Integer, db.ForeignKey('schools.id'), nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def summary(self):
        return f"{self.full_name} (Class: {self.class_name}) - {self.city or ''}, {self.pin or ''}"

    def __repr__(self):
        return f"<Student {self.full_name} | Class: {self.class_name}>"
