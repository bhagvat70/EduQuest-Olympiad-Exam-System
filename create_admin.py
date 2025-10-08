from app import app, db
from models.user import User
from models.school import School
from models.student import Student
from models.exam import Exam
from models.question import Question
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta

with app.app_context():

    # Super Admin
    admin = User.query.filter_by(email="admin@eduquest.com").first()
    if not admin:
        admin = User(username="SuperAdmin", email="admin@eduquest.com", role="admin")
        admin.set_password("Admin@123")
        db.session.add(admin)
        print("Super Admin created: admin@eduquest.com / Admin@123")

    # School Admin
    school_admin = User.query.filter_by(email="school@eduquest.com").first()
    if not school_admin:
        school_admin = User(username="Greenwood High", email="school@eduquest.com", role="school")
        school_admin.set_password("School@123")
        db.session.add(school_admin)
        print("School Admin created: school@eduquest.com / School@123")

    db.session.commit()

    # School
    school = School.query.filter_by(user_id=school_admin.id).first()
    if not school:
        school = School(name="Greenwood High", address="123 Park Ave", user_id=school_admin.id)
        db.session.add(school)
        print("School created: Greenwood High")

    db.session.commit()

    # Student
    student_user = User.query.filter_by(email="student@eduquest.com").first()
    if not student_user:
        student_user = User(username="John Student", email="student@eduquest.com", role="student")
        student_user.set_password("Student@123")
        db.session.add(student_user)
        print("Student User created: student@eduquest.com / Student@123")

    db.session.commit()

    student = Student.query.filter_by(user_id=student_user.id).first()
    if not student:
        student = Student(full_name="John Student", class_name="8", user_id=student_user.id, school_id=school.id)
        db.session.add(student)
        print("Student profile created")

    db.session.commit()

    # Exam
    exam = Exam.query.filter_by(title="Math Olympiad").first()
    if not exam:
        exam = Exam(
            title="Math Olympiad",
            subject="Math",
            date=datetime.utcnow() + timedelta(days=2),
            duration_minutes=30,
            total_marks=5,
            active=True,
            school_id=school.id
        )
        db.session.add(exam)
        print("Exam created: Math Olympiad")

    db.session.commit()

    # Questions
    if not exam.questions:
        q1 = Question(exam_id=exam.id, question_text="2 + 2 = ?", option_a="3", option_b="4", option_c="5", option_d="6", correct_option='B', marks=1)
        q2 = Question(exam_id=exam.id, question_text="5 * 3 = ?", option_a="15", option_b="10", option_c="8", option_d="20", correct_option='A', marks=2)
        q3 = Question(exam_id=exam.id, question_text="10 - 4 = ?", option_a="5", option_b="6", option_c="7", option_d="8", correct_option='B', marks=2)
        db.session.add_all([q1, q2, q3])
        print("Questions seeded")

    db.session.commit()

    print("Seeding done.")
