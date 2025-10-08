from extensions import db
from datetime import datetime


class Exam(db.Model):
    __tablename__ = 'exams'

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(150), nullable=False)
    subject = db.Column(db.String(100), nullable=True)
    description = db.Column(db.Text, nullable=True)
    total_marks = db.Column(db.Integer, nullable=False, default=100)
    duration_minutes = db.Column(db.Integer, nullable=False, default=60)
    date = db.Column(db.DateTime, nullable=True)
    time_window_minutes = db.Column(db.Integer, nullable=True)
    active = db.Column(db.Boolean, nullable=False, default=False)  # Changed default to False
    is_approved = db.Column(db.Boolean, nullable=False, default=False)  # New field for approval
    price_inr = db.Column(db.Float, nullable=True, default=0.0)
    class_name = db.Column(db.String(20), nullable=True)  # e.g., Class/Grade filter

    subject_id = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=True)
    school_id = db.Column(db.Integer, db.ForeignKey('schools.id'), nullable=True)
    created_by_admin_id = db.Column(db.Integer, db.ForeignKey('general_admins.id'), nullable=True)  # Who created this exam

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    created_by_admin = db.relationship("GeneralAdmin", backref="created_exams")

    def summary(self):
        return f"{self.title} - {self.total_marks} Marks | Duration: {self.duration_minutes} mins | Active: {self.active} | Approved: {self.is_approved} | Price: ₹{self.price_inr or 0} | Class: {self.class_name or '-'}"

    def __repr__(self):
        return f"<Exam {self.title} | Active: {self.active} | Approved: {self.is_approved}>"
