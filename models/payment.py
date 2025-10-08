from extensions import db
from datetime import datetime

class Payment(db.Model):
    __tablename__ = 'payments'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=True)
    school_id = db.Column(db.Integer, db.ForeignKey('schools.id'), nullable=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id'), nullable=True)
    amount = db.Column(db.Float)
    status = db.Column(db.String(20), default='pending')  # pending / success / failed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    student = db.relationship('Student', backref='payments', lazy=True)
    exam = db.relationship('Exam', backref='payments', lazy=True)
    school = db.relationship('School', backref='payments', lazy=True)
