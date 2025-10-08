from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file, make_response
from flask_login import login_required, current_user
from extensions import db
from models.exam import Exam
from models.question import Question
from models.school import School
from models.student import Student
from models.result import Result
from models.payment import Payment
from models.general_admin import GeneralAdmin
from models.user import User
from datetime import datetime
import io
import csv

general_admin_bp = Blueprint('general_admin', __name__, url_prefix='/general_admin')


def require_general_admin():
    return current_user.is_authenticated and current_user.is_general_admin()


@general_admin_bp.before_request
def guard_general_admin():
    if request.endpoint and request.endpoint.startswith('general_admin.'):
        if not require_general_admin():
            flash('General Admin access required.', 'error')
            return redirect(url_for('auth.login'))


@general_admin_bp.route('/dashboard')
@login_required
def dashboard():
    # Get current general admin
    general_admin = GeneralAdmin.query.filter_by(user_id=current_user.id).first()
    
    # Statistics
    total_exams = Exam.query.filter_by(created_by_admin_id=general_admin.id).count()
    total_schools = School.query.count()
    total_students = Student.query.count()
    total_payments = Payment.query.count()
    
    # Recent exams created by this admin
    recent_exams = Exam.query.filter_by(created_by_admin_id=general_admin.id)\
        .order_by(Exam.created_at.desc()).limit(10).all()
    
    return render_template('general_admin_dashboard.html',
                           general_admin=general_admin,
                           total_exams=total_exams,
                           total_schools=total_schools,
                           total_students=total_students,
                           total_payments=total_payments,
                           recent_exams=recent_exams)


# ---------------- Exam Management ----------------
@general_admin_bp.route('/exams')
@login_required
def exams():
    general_admin = GeneralAdmin.query.filter_by(user_id=current_user.id).first()
    exams = Exam.query.filter_by(created_by_admin_id=general_admin.id)\
        .order_by(Exam.created_at.desc()).all()
    return render_template('general_admin_exams.html', exams=exams)


@general_admin_bp.route('/exams/create', methods=['GET', 'POST'])
@login_required
def create_exam():
    if request.method == 'POST':
        general_admin = GeneralAdmin.query.filter_by(user_id=current_user.id).first()
        
        title = request.form.get('title')
        subject = request.form.get('subject')
        description = request.form.get('description')
        total_marks = int(request.form.get('total_marks') or 100)
        duration_minutes = int(request.form.get('duration_minutes') or 60)
        price_inr = float(request.form.get('price_inr') or 0)
        class_name = request.form.get('class_name')
        exam_date_str = request.form.get('exam_date')
        
        # Parse exam date
        exam_date = None
        if exam_date_str:
            try:
                exam_date = datetime.strptime(exam_date_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid exam date format.', 'error')
                return redirect(url_for('general_admin.create_exam'))
        
        exam = Exam(
            title=title,
            subject=subject,
            description=description,
            total_marks=total_marks,
            duration_minutes=duration_minutes,
            price_inr=price_inr,
            class_name=class_name,
            date=exam_date,
            created_by_admin_id=general_admin.id,
            is_approved=False,  # Needs super admin approval
            active=False
        )
        
        db.session.add(exam)
        db.session.commit()
        
        flash('Exam created successfully! It will be sent to Super Admin for approval.', 'success')
        return redirect(url_for('general_admin.exams'))
    
    return render_template('general_admin_create_exam.html')


@general_admin_bp.route('/exams/<int:exam_id>/questions', methods=['GET', 'POST'])
@login_required
def manage_questions(exam_id):
    general_admin = GeneralAdmin.query.filter_by(user_id=current_user.id).first()
    exam = Exam.query.filter_by(id=exam_id, created_by_admin_id=general_admin.id).first_or_404()
    
    if request.method == 'POST':
        question_text = request.form.get('question_text')
        option_a = request.form.get('option_a')
        option_b = request.form.get('option_b')
        option_c = request.form.get('option_c')
        option_d = request.form.get('option_d')
        correct_option = request.form.get('correct_option')
        marks = float(request.form.get('marks') or 1)
        
        question = Question(
            exam_id=exam.id,
            question_text=question_text,
            option_a=option_a,
            option_b=option_b,
            option_c=option_c,
            option_d=option_d,
            correct_option=correct_option,
            marks=marks,
            question_type='mcq'
        )
        
        db.session.add(question)
        db.session.commit()
        
        flash('Question added successfully!', 'success')
        return redirect(url_for('general_admin.manage_questions', exam_id=exam.id))
    
    questions = Question.query.filter_by(exam_id=exam.id).order_by(Question.id.asc()).all()
    return render_template('general_admin_questions.html', exam=exam, questions=questions)


@general_admin_bp.route('/exams/<int:exam_id>/questions/<int:question_id>/delete', methods=['POST'])
@login_required
def delete_question(exam_id, question_id):
    general_admin = GeneralAdmin.query.filter_by(user_id=current_user.id).first()
    exam = Exam.query.filter_by(id=exam_id, created_by_admin_id=general_admin.id).first_or_404()
    question = Question.query.filter_by(id=question_id, exam_id=exam.id).first_or_404()
    
    db.session.delete(question)
    db.session.commit()
    
    flash('Question deleted successfully!', 'success')
    return redirect(url_for('general_admin.manage_questions', exam_id=exam.id))


# ---------------- View Schools ----------------
@general_admin_bp.route('/schools')
@login_required
def schools():
    schools = School.query.order_by(School.created_at.desc()).all()
    return render_template('general_admin_schools.html', schools=schools)


@general_admin_bp.route('/schools/export')
@login_required
def export_schools():
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['School ID', 'School Name', 'Address', 'Phone', 'Email', 'Created Date'])
    
    schools = School.query.join(User, School.user_id == User.id).order_by(School.created_at.desc()).all()
    
    for school in schools:
        user = User.query.get(school.user_id)
        writer.writerow([
            school.id,
            school.name,
            school.address,
            school.phone,
            user.email if user else 'N/A',
            school.created_at.strftime('%Y-%m-%d %H:%M:%S')
        ])
    
    output.seek(0)
    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = 'attachment; filename=schools_export.csv'
    return response


# ---------------- View Students ----------------
@general_admin_bp.route('/students')
@login_required
def students():
    students = Student.query.order_by(Student.created_at.desc()).all()
    return render_template('general_admin_students.html', students=students)


@general_admin_bp.route('/students/export')
@login_required
def export_students():
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Student ID', 'Full Name', 'Class', 'Phone', 'Email', 'Created Date'])
    
    students = Student.query.join(User, Student.user_id == User.id).order_by(Student.created_at.desc()).all()
    
    for student in students:
        user = User.query.get(student.user_id)
        writer.writerow([
            student.id,
            student.full_name,
            student.class_name,
            student.phone,
            user.email if user else 'N/A',
            student.created_at.strftime('%Y-%m-%d %H:%M:%S')
        ])
    
    output.seek(0)
    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = 'attachment; filename=students_export.csv'
    return response


# ---------------- Payment Details ----------------
@general_admin_bp.route('/payments')
@login_required
def payments():
    payments = Payment.query.order_by(Payment.created_at.desc()).all()
    return render_template('general_admin_payments.html', payments=payments)


# ---------------- Export Results ----------------
@general_admin_bp.route('/export_results')
@login_required
def export_results():
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Result ID', 'Exam Title', 'Student Name', 'Score', 'Date'])
    
    results = Result.query.join(Exam).join(Student, Result.user_id == Student.user_id).order_by(Result.created_at.desc()).all()
    
    for result in results:
        exam = Exam.query.get(result.exam_id)
        student = Student.query.get(result.user_id)
        writer.writerow([
            result.id,
            exam.title if exam else 'N/A',
            student.full_name if student else 'N/A',
            result.score,
            result.created_at
        ])
    
    output.seek(0)
    now = datetime.utcnow().strftime('%Y%m%d_%H%M')
    return send_file(
        io.BytesIO(output.getvalue().encode('utf-8')),
        mimetype='text/csv',
        as_attachment=True,
        download_name=f"all_results_{now}.csv"
    )
