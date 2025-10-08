# models/attempt.py
from extensions import db
from datetime import datetime

class Attempt(db.Model):
    __tablename__ = 'attempts'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id', ondelete='CASCADE'), nullable=False)
    started_at = db.Column(db.DateTime, default=datetime.utcnow)
    submitted_at = db.Column(db.DateTime, nullable=True)
    score = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(20), default="In Progress")  # In Progress / Completed

    def __repr__(self):
        return f"<Attempt Student:{self.student_id} Exam:{self.exam_id} Score:{self.score}>"
