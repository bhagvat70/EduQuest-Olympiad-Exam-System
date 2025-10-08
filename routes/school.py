# routes/school.py
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, send_file
from flask_login import login_required, current_user
from extensions import db
from models.school import School
from models.student import Student
from models.exam import Exam
from models.question import Question
from models.result import Result
from models.attempt import Attempt

import io
import csv
from datetime import datetime

school_bp = Blueprint('school', __name__, url_prefix='/school')


def require_school_login():
    if not current_user.is_authenticated or session.get('role') != 'school':
        flash('Please login as a school to access this page.', 'error')
        return False
    return True


@school_bp.route('/dashboard')
@login_required
def dashboard():
    if not require_school_login():
        return redirect(url_for('auth.login_school'))

    school = School.query.filter_by(user_id=current_user.id).first()
    if not school:
        flash('School profile not found.', 'error')
        return redirect(url_for('auth.register_school'))

    school_name = school.name
    total_students = Student.query.filter_by(school_id=school.id).count()

    upcoming_exams = Exam.query.filter(Exam.school_id == school.id, Exam.date >= datetime.utcnow())\
        .order_by(Exam.date.asc()).limit(5).all()
    upcoming_count = Exam.query.filter(Exam.school_id == school.id, Exam.date >= datetime.utcnow()).count()

    recent_results = Result.query.join(Exam, Result.exam_id == Exam.id)\
        .join(Student, Student.school_id == Exam.school_id)\
        .filter(Exam.school_id == school.id)\
        .order_by(Result.created_at.desc()).limit(5).all()

    students = Student.query.filter_by(school_id=school.id).order_by(Student.full_name.asc()).limit(10).all()

    return render_template(
        'school_dashboard.html',
        school=school,
        school_name=school_name,
        total_students=total_students,
        upcoming_exams=upcoming_exams,
        upcoming_count=upcoming_count,
        recent_results=recent_results,
        students=students,
    )


@school_bp.route('/students', methods=['GET', 'POST'])
@login_required
def manage_students():
    if not require_school_login():
        return redirect(url_for('auth.login_school'))

    school = School.query.filter_by(user_id=current_user.id).first()
    if not school:
        flash('School profile not found. Please register your school first.', 'error')
        return redirect(url_for('auth.register_school'))

    if request.method == 'POST':
        name = request.form.get('full_name')
        email = request.form.get('email')
        grade = request.form.get('grade')
        phone = request.form.get('phone') or None
        city = (request.form.get('city') or '').strip() or None
        pin = (request.form.get('pin') or '').strip() or None

        if not name or not email or not grade:
            flash('Name, email and grade are required.', 'error')
            return redirect(url_for('school.manage_students'))

        from models.user import User
        if User.query.filter_by(email=email).first():
            flash('Email already exists. Please use a different email.', 'error')
            return redirect(url_for('school.manage_students'))

        student_user = User(username=name, email=email, role='student')
        temp_password = 'ChangeMe123!'
        student_user.set_password(temp_password)
        db.session.add(student_user)
        db.session.commit()

        new_student = Student(
            full_name=name,
            class_name=grade,
            user_id=student_user.id,
            school_id=school.id,
            phone=phone,
            city=city,
            pin=pin,
        )
        db.session.add(new_student)
        db.session.commit()

        flash(f'Student added successfully! (Temp password: {temp_password})', 'success')
        return redirect(url_for('school.manage_students'))

    search = request.args.get('q', '').strip()
    query = Student.query.filter_by(school_id=school.id)
    if search:
        query = query.filter(Student.full_name.ilike(f"%{search}%"))
    students = query.order_by(Student.full_name.asc()).limit(200).all()

    return render_template('school_students.html', school=school, students=students, q=search)


@school_bp.route('/students/<int:student_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_student(student_id):
    if not require_school_login():
        return redirect(url_for('auth.login_school'))

    school = School.query.filter_by(user_id=current_user.id).first()
    student = Student.query.get_or_404(student_id)

    if not school or student.school_id != school.id:
        flash('Not authorized to edit this student.', 'error')
        return redirect(url_for('school.manage_students'))

    if request.method == 'POST':
        full_name = (request.form.get('full_name') or '').strip()
        class_name = (request.form.get('class_name') or '').strip()
        phone = (request.form.get('phone') or '').strip() or None
        city = (request.form.get('city') or '').strip() or None
        pin = (request.form.get('pin') or '').strip() or None
        email = (request.form.get('email') or '').strip()

        if not full_name or not class_name:
            flash('Name and class are required.', 'error')
            return redirect(url_for('school.edit_student', student_id=student.id))

        # Update basic fields
        student.full_name = full_name
        student.class_name = class_name
        student.phone = phone
        student.city = city
        student.pin = pin

        # Optionally update linked user email and username
        try:
            linked_user = getattr(student, 'user', None)
            if linked_user:
                from models.user import User
                if email and email != linked_user.email:
                    # Ensure unique email
                    if User.query.filter(User.email == email, User.id != linked_user.id).first():
                        flash('Email already in use by another account.', 'error')
                        return redirect(url_for('school.edit_student', student_id=student.id))
                    linked_user.email = email
                # Keep username aligned with full name for simplicity
                linked_user.username = full_name

            db.session.commit()
            flash('Student details updated.', 'success')
            return redirect(url_for('school.manage_students'))
        except Exception as e:
            db.session.rollback()
            flash(f'Failed to update student: {str(e)}', 'error')
            return redirect(url_for('school.edit_student', student_id=student.id))

    # GET - render form with current values
    return render_template('school_student_edit.html', school=school, student=student)


@school_bp.route('/students/<int:student_id>/delete', methods=['POST'])
@login_required
def delete_student(student_id):
    if not require_school_login():
        return redirect(url_for('auth.login_school'))
    school = School.query.filter_by(user_id=current_user.id).first()
    student = Student.query.get_or_404(student_id)
    if not school or student.school_id != school.id:
        flash('Not authorized to delete this student.', 'error')
        return redirect(url_for('school.manage_students'))
    try:
        # Also remove the linked user account if present
        linked_user = getattr(student, 'user', None)
        db.session.delete(student)
        if linked_user:
            db.session.delete(linked_user)
        db.session.commit()
        flash('Student deleted.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Failed to delete student: {str(e)}', 'error')
    return redirect(url_for('school.manage_students'))


@school_bp.route('/exams/create', methods=['GET', 'POST'])
@login_required
def create_exam():
    if not require_school_login():
        return redirect(url_for('auth.login_school'))

    if request.method == 'POST':
        try:
            title = request.form.get('title')
            subject = request.form.get('subject')
            date_str = request.form.get('start_time')
            duration_minutes = int(request.form.get('duration') or 0)
            total_marks = int(request.form.get('total_questions') or 0)
            price_inr = float(request.form.get('price_inr') or 0)
            active_flag = True if request.form.get('active') == 'on' else False

            school = School.query.filter_by(user_id=current_user.id).first()

            exam = Exam(
                title=title,
                subject=subject,
                date=datetime.fromisoformat(date_str) if date_str else None,
                duration_minutes=duration_minutes,
                total_marks=total_marks,
                price_inr=price_inr,
                school_id=school.id if school else None,
                active=active_flag,
            )
            db.session.add(exam)
            db.session.commit()

            flash('Exam created successfully. Now add questions to it.', 'success')
            return redirect(url_for('school.manage_exam_questions', exam_id=exam.id))

        except Exception as e:
            db.session.rollback()
            flash(f'Error creating exam: {str(e)}', 'error')
            return redirect(url_for('school.dashboard'))

    return render_template('school_create_exam.html')


@school_bp.route('/exams/<int:exam_id>/questions', methods=['GET', 'POST'])
@login_required
def manage_exam_questions(exam_id):
    if not require_school_login():
        return redirect(url_for('auth.login_school'))

    school = School.query.filter_by(user_id=current_user.id).first()
    exam = Exam.query.get_or_404(exam_id)
    if not school or exam.school_id != school.id:
        flash('You do not have permission to manage this exam.', 'error')
        return redirect(url_for('school.dashboard'))

    if request.method == 'POST':
        question_text = (request.form.get('question_text') or '').strip()
        option_a = request.form.get('option_a') or ''
        option_b = request.form.get('option_b') or ''
        option_c = request.form.get('option_c') or ''
        option_d = request.form.get('option_d') or ''
        correct_option = (request.form.get('correct_option') or '').strip().upper() or None
        marks = float(request.form.get('marks') or 1)

        if not question_text:
            flash('Question text is required.', 'error')
            return redirect(url_for('school.manage_exam_questions', exam_id=exam.id))

        q = Question(
            exam_id=exam.id,
            question_text=question_text,
            option_a=option_a,
            option_b=option_b,
            option_c=option_c,
            option_d=option_d,
            correct_option=correct_option,
            question_type='mcq',
            marks=marks,
        )
        db.session.add(q)
        db.session.commit()
        flash('Question added.', 'success')
        return redirect(url_for('school.manage_exam_questions', exam_id=exam.id))

    questions = Question.query.filter_by(exam_id=exam.id).order_by(Question.id.asc()).all()
    return render_template('school_exam_questions.html', exam=exam, questions=questions)


@school_bp.route('/exams/<int:exam_id>/toggle', methods=['POST'])
@login_required
def toggle_exam_active(exam_id):
    if not require_school_login():
        return redirect(url_for('auth.login_school'))
    school = School.query.filter_by(user_id=current_user.id).first()
    exam = Exam.query.get_or_404(exam_id)
    if not school or exam.school_id != school.id:
        flash('Not authorized to modify this exam.', 'error')
        return redirect(url_for('school.dashboard'))
    exam.active = not bool(exam.active)
    db.session.commit()
    flash(f"Exam status updated to {'Active' if exam.active else 'Inactive'}.", 'success')
    ref = request.args.get('ref') or 'dashboard'
    if ref == 'questions':
        return redirect(url_for('school.manage_exam_questions', exam_id=exam.id))
    return redirect(url_for('school.dashboard'))


@school_bp.route('/exams/<int:exam_id>/questions/<int:question_id>/delete', methods=['POST'])
@login_required
def delete_exam_question(exam_id, question_id):
    if not require_school_login():
        return redirect(url_for('auth.login_school'))
    school = School.query.filter_by(user_id=current_user.id).first()
    exam = Exam.query.get_or_404(exam_id)
    if not school or exam.school_id != school.id:
        flash('Not authorized to modify this exam.', 'error')
        return redirect(url_for('school.dashboard'))
    q = Question.query.filter_by(id=question_id, exam_id=exam.id).first()
    if not q:
        flash('Question not found.', 'error')
        return redirect(url_for('school.manage_exam_questions', exam_id=exam.id))
    db.session.delete(q)
    db.session.commit()
    flash('Question deleted.', 'success')
    return redirect(url_for('school.manage_exam_questions', exam_id=exam.id))


@school_bp.route('/exams/<int:exam_id>/delete', methods=['POST'])
@login_required
def delete_exam(exam_id):
    if not require_school_login():
        return redirect(url_for('auth.login_school'))
    school = School.query.filter_by(user_id=current_user.id).first()
    exam = Exam.query.get_or_404(exam_id)
    if not school or exam.school_id != school.id:
        flash('Not authorized to delete this exam.', 'error')
        return redirect(url_for('school.dashboard'))

    try:
        # Delete related entities first to avoid FK errors
        Attempt.query.filter_by(exam_id=exam.id).delete()
        Result.query.filter_by(exam_id=exam.id).delete()
        Question.query.filter_by(exam_id=exam.id).delete()
        db.session.delete(exam)
        db.session.commit()
        flash('Exam deleted successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Failed to delete exam: {str(e)}', 'error')

    return redirect(url_for('school.dashboard'))

@school_bp.route('/results')
@login_required
def results():
    if not require_school_login():
        return redirect(url_for('auth.login_school'))

    school = School.query.filter_by(user_id=current_user.id).first()
    if not school:
        flash('School profile not found.', 'error')
        return redirect(url_for('auth.register_school'))

    results = Result.query.join(Exam, Result.exam_id == Exam.id)\
        .filter(Exam.school_id == school.id)\
        .order_by(Result.created_at.desc()).limit(200).all()

    return render_template('school_results.html', school=school, results=results)


@school_bp.route('/students/export')
@login_required
def export_students_csv():
    if not require_school_login():
        return redirect(url_for('auth.login_school'))

    school = School.query.filter_by(user_id=current_user.id).first()
    if not school:
        flash('School profile not found.', 'error')
        return redirect(url_for('auth.register_school'))

    students = Student.query.filter_by(school_id=school.id).order_by(Student.full_name.asc()).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', 'Full Name', 'Email', 'Class', 'Phone', 'City', 'Pin', 'Created At'])
    for s in students:
        email = s.user.email if getattr(s, 'user', None) else ''
        writer.writerow([
            s.id,
            s.full_name,
            email,
            getattr(s, 'class_name', ''),
            getattr(s, 'phone', ''),
            getattr(s, 'city', ''),
            getattr(s, 'pin', ''),
            getattr(s, 'created_at', '')
        ])

    output.seek(0)
    now = datetime.utcnow().strftime('%Y%m%d_%H%M')
    return send_file(
        io.BytesIO(output.getvalue().encode('utf-8')),
        mimetype='text/csv',
        as_attachment=True,
        download_name=f"{school.name}_students_{now}.csv",
    )


@school_bp.route('/logout')
@login_required
def logout():
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('auth.login_school'))
