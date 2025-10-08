from extensions import db
from datetime import datetime


class Question(db.Model):
    __tablename__ = 'questions'

    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exams.id', ondelete='CASCADE'), nullable=False)

    question_text = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(255), nullable=True)
    option_b = db.Column(db.String(255), nullable=True)
    option_c = db.Column(db.String(255), nullable=True)
    option_d = db.Column(db.String(255), nullable=True)

    correct_option = db.Column(db.String(1), nullable=True)  # 'A','B','C','D' (nullable for essay)

    question_type = db.Column(db.String(20), nullable=False, default='mcq')  # mcq, essay
    marks = db.Column(db.Float, nullable=False, default=1.0)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    exam = db.relationship('Exam', backref=db.backref('questions', lazy=True, cascade='all, delete-orphan'))

    def check_answer(self, answer):
        if self.question_type != 'mcq' or not self.correct_option:
            return False
        return str(answer).strip().upper() == self.correct_option.upper()

    def summary(self):
        return f"Q{self.id} (Exam {self.exam_id}): {self.question_text[:50]}..."

    def __repr__(self):
        return f"<Question {self.id} | Exam {self.exam_id} | Type: {self.question_type}>"

