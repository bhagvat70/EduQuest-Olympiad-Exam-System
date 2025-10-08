from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash, send_file
from flask_login import login_required, current_user
from extensions import db
from models.exam import Exam
from models.question import Question
from models.school import School
from models.user import User
from models.general_admin import GeneralAdmin
from models.result import Result
from models.payment import Payment
from models.student import Student
from datetime import datetime
import io
import csv

superadmin_bp = Blueprint('superadmin', __name__, url_prefix='/superadmin')


def require_super_admin():
    return current_user.is_authenticated and current_user.is_superadmin()


@superadmin_bp.before_request
def guard_super_admin():
    if request.endpoint and request.endpoint.startswith('superadmin.'):
        if not require_super_admin():
            flash('Super Admin access required.', 'error')
            return redirect(url_for('auth.login'))


@superadmin_bp.route('/dashboard')
@login_required
def dashboard():
    # Dashboard statistics
    total_schools = School.query.count()
    total_users = User.query.count()
    total_exams = Exam.query.count()
    total_results = Result.query.count()
    total_general_admins = GeneralAdmin.query.count()
    
    # Pending approvals
    pending_general_admins = User.query.filter_by(role='general_admin', is_approved=False).all()
    pending_schools = User.query.filter_by(role='school', is_approved=False).all()
    pending_exams = Exam.query.filter_by(is_approved=False).all()
    
    # Recent activity
    recent_exams = Exam.query.order_by(Exam.created_at.desc()).limit(10).all()
    
    return render_template('superadmin_dashboard.html',
                           total_schools=total_schools,
                           total_users=total_users,
                           total_exams=total_exams,
                           total_results=total_results,
                           total_general_admins=total_general_admins,
                           pending_general_admins=pending_general_admins,
                           pending_schools=pending_schools,
                           pending_exams=pending_exams,
                           recent_exams=recent_exams)


# ---------------- Approvals Section ----------------
@superadmin_bp.route('/approvals')
@login_required
def approvals():
    pending_general_admins = User.query.filter_by(role='general_admin', is_approved=False).all()
    pending_schools = User.query.filter_by(role='school', is_approved=False).all()
    pending_exams = Exam.query.filter_by(is_approved=False).all()
    approved_exams = Exam.query.filter_by(is_approved=True).order_by(Exam.created_at.desc()).all()
    
    return render_template('superadmin_approvals.html',
                           pending_general_admins=pending_general_admins,
                           pending_schools=pending_schools,
                           pending_exams=pending_exams,
                           approved_exams=approved_exams)


@superadmin_bp.route('/approve_general_admin/<int:user_id>', methods=['POST'])
@login_required
def approve_general_admin(user_id):
    user = User.query.get_or_404(user_id)
    if user.role == 'general_admin':
        user.is_approved = True
        db.session.commit()
        flash(f'General Admin {user.username} has been approved.', 'success')
    return redirect(url_for('superadmin.approvals'))


@superadmin_bp.route('/reject_general_admin/<int:user_id>', methods=['POST'])
@login_required
def reject_general_admin(user_id):
    user = User.query.get_or_404(user_id)
    if user.role == 'general_admin':
        # Delete the user and their profile
        general_admin = GeneralAdmin.query.filter_by(user_id=user.id).first()
        if general_admin:
            db.session.delete(general_admin)
        db.session.delete(user)
        db.session.commit()
        flash(f'General Admin {user.username} has been rejected and removed.', 'success')
    return redirect(url_for('superadmin.approvals'))


@superadmin_bp.route('/approve_school/<int:user_id>', methods=['POST'])
@login_required
def approve_school(user_id):
    user = User.query.get_or_404(user_id)
    if user.role == 'school':
        user.is_approved = True
        db.session.commit()
        flash(f'School {user.username} has been approved.', 'success')
    return redirect(url_for('superadmin.approvals'))


@superadmin_bp.route('/reject_school/<int:user_id>', methods=['POST'])
@login_required
def reject_school(user_id):
    user = User.query.get_or_404(user_id)
    if user.role == 'school':
        # Delete the user and their profile
        school = School.query.filter_by(user_id=user.id).first()
        if school:
            db.session.delete(school)
        db.session.delete(user)
        db.session.commit()
        flash(f'School {user.username} has been rejected and removed.', 'success')
    return redirect(url_for('superadmin.approvals'))


@superadmin_bp.route('/approve_exam/<int:exam_id>', methods=['POST'])
@login_required
def approve_exam(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    exam.is_approved = True
    exam.active = True  # Auto-activate when approved
    db.session.commit()
    flash(f'Exam "{exam.title}" has been approved and activated.', 'success')
    return redirect(url_for('superadmin.approvals'))


@superadmin_bp.route('/reject_exam/<int:exam_id>', methods=['POST'])
@login_required
def reject_exam(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    # Delete the exam and all related data
    Question.query.filter_by(exam_id=exam.id).delete()
    Result.query.filter_by(exam_id=exam.id).delete()
    db.session.delete(exam)
    db.session.commit()
    flash(f'Exam "{exam.title}" has been rejected and removed.', 'success')
    return redirect(url_for('superadmin.approvals'))


# Exams CRUD
@superadmin_bp.route('/exams')
@login_required
def list_exams():
    exams = Exam.query.order_by(Exam.created_at.desc()).all()
    return render_template('superadmin_exams_list.html', examsEx=exams)


@superadmin_bp.route('/exams/create', methods=['GET', 'POST'])
@login_required
def create_exam():
    if request.method == 'POST':
        title = request.form.get('title')
        subject = request.form.get('subject')
        date_str = request.form.get('date')
        duration = int(request.form.get('duration_minutes') or 60)
        total_marks = int(request.form.get('total_marks') or 100)
        price_inr = float(request.form.get('price_inr') or 0)
        class_name = (request.form.get('class_name') or '').strip() or None
        active = request.form.get('active') in ('1', 'true', 'on')
        exam = Exam(
            title=title,
            subject=subject,
            date=datetime.fromisoformat(date_str) if date_str else None,
            duration_minutes=duration,
            total_marks=total_marks,
            price_inr=price_inr,
            class_name=class_name,
            active=active,
        )
        db.session.add(exam)
        db.session.commit()
        flash('Exam created.', 'success')
        return redirect(url_for('superadmin.edit_exam', exam_id=exam.id))
    return render_template('superadmin_exam_form.html', exam=None)


@superadmin_bp.route('/exams/<int:exam_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_exam(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    if request.method == 'POST':
        exam.title = request.form.get('title') or exam.title
        exam.subject = request.form.get('subject') or exam.subject
        date_str = request.form.get('date')
        exam.date = datetime.fromisoformat(date_str) if date_str else exam.date
        exam.duration_minutes = int(request.form.get('duration_minutes') or exam.duration_minutes)
        exam.total_marks = int(request.form.get('total_marks') or exam.total_marks)
        exam.class_name = (request.form.get('class_name') or exam.class_name)
        exam.price_inr = float(request.form.get('price_inr') or exam.price_inr or 0)
        active_field = request.form.get('active')
        # Checkbox posts nothing when unchecked, so treat missing as False
        exam.active = True if (active_field in ('1', 'true', 'on')) else False
        db.session.commit()
        flash('Exam updated.', 'success')
        return redirect(url_for('superadmin.edit_exam', exam_id=exam.id))
    questions = Question.query.filter_by(exam_id=exam.id).order_by(Question.id.asc()).all()
    return render_template('superadmin_exam_form.html', exam=exam, questions=questions)


@superadmin_bp.route('/exams/<int:exam_id>/questions/add', methods=['POST'])
@login_required
def add_question(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    text = request.form.get('question_text')
    option_a = request.form.get('option_a')
    option_b = request.form.get('option_b')
    option_c = request.form.get('option_c')
    option_d = request.form.get('option_d')
    correct = (request.form.get('correct_option') or '').upper()
    marks = float(request.form.get('marks') or 1)

    if not text or not correct or correct not in ('A','B','C','D'):
        flash('Provide question text and valid correct option (A/B/C/D).', 'error')
        return redirect(url_for('superadmin.edit_exam', exam_id=exam.id))

    q = Question(exam_id=exam.id, question_text=text,
                 option_a=option_a, option_b=option_b, option_c=option_c, option_d=option_d,
                 correct_option=correct, marks=marks, question_type='mcq')
    db.session.add(q)
    db.session.commit()
    flash('Question added.', 'success')
    return redirect(url_for('superadmin.edit_exam', exam_id=exam.id))


@superadmin_bp.route('/exams/<int:exam_id>/questions/<int:question_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_question(exam_id, question_id):
    exam = Exam.query.get_or_404(exam_id)
    question = Question.query.get_or_404(question_id)
    
    if request.method == 'POST':
        question.question_text = request.form.get('question_text')
        question.option_a = request.form.get('option_a')
        question.option_b = request.form.get('option_b')
        question.option_c = request.form.get('option_c')
        question.option_d = request.form.get('option_d')
        question.correct_option = (request.form.get('correct_option') or '').upper()
        question.marks = float(request.form.get('marks') or 1)
        
        if not question.question_text or not question.correct_option or question.correct_option not in ('A','B','C','D'):
            flash('Provide question text and valid correct option (A/B/C/D).', 'error')
            return redirect(url_for('superadmin.edit_question', exam_id=exam_id, question_id=question_id))
        
        db.session.commit()
        flash('Question updated.', 'success')
        return redirect(url_for('superadmin.edit_exam', exam_id=exam_id))
    
    return render_template('superadmin_edit_question.html', exam=exam, question=question)


@superadmin_bp.route('/exams/<int:exam_id>/questions/<int:question_id>/delete', methods=['POST'])
@login_required
def delete_question(exam_id, question_id):
    q = Question.query.get_or_404(question_id)
    db.session.delete(q)
    db.session.commit()
    flash('Question deleted.', 'success')
    return redirect(url_for('superadmin.edit_exam', exam_id=exam_id))


@superadmin_bp.route('/exams/<int:exam_id>/delete', methods=['POST'])
@login_required
def delete_exam(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    # Explicitly delete dependents first to avoid FK errors on SQLite
    Question.query.filter_by(exam_id=exam.id).delete(synchronize_session=False)
    from models.result import Result
    from models.attempt import Attempt
    Result.query.filter_by(exam_id=exam.id).delete(synchronize_session=False)
    Attempt.query.filter_by(exam_id=exam.id).delete(synchronize_session=False)
    db.session.delete(exam)
    db.session.commit()
    flash('Exam deleted.', 'success')
    return redirect(url_for('superadmin.approvals'))


@superadmin_bp.route('/exams/<int:exam_id>/activate', methods=['POST'])
@login_required
def activate_exam(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    exam.active = True
    db.session.commit()
    flash('Exam activated.', 'success')
    return redirect(url_for('superadmin.approvals'))


@superadmin_bp.route('/exams/<int:exam_id>/deactivate', methods=['POST'])
@login_required
def deactivate_exam(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    exam.active = False
    db.session.commit()
    flash('Exam deactivated.', 'success')
    return redirect(url_for('superadmin.approvals'))


# General Admins overview
@superadmin_bp.route('/general_admins')
@login_required
def general_admins():
    # Get all general admins with their user info
    general_admins = db.session.query(GeneralAdmin, User).join(User, GeneralAdmin.user_id == User.id).order_by(GeneralAdmin.created_at.desc()).all()
    return render_template('superadmin_general_admins.html', general_admins=general_admins)


@superadmin_bp.route('/general_admins/<int:admin_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_general_admin(admin_id):
    general_admin = GeneralAdmin.query.get_or_404(admin_id)
    user = User.query.get(general_admin.user_id)
    
    if request.method == 'POST':
        # Update general admin profile
        general_admin.full_name = request.form.get('full_name', general_admin.full_name)
        general_admin.phone = request.form.get('phone', general_admin.phone)
        general_admin.organization = request.form.get('organization', general_admin.organization)
        general_admin.designation = request.form.get('designation', general_admin.designation)
        
        # Update user info
        user.email = request.form.get('email', user.email)
        user.username = request.form.get('username', user.username)
        
        # Update approval status
        is_approved = request.form.get('is_approved') == 'on'
        user.is_approved = is_approved
        
        db.session.commit()
        flash('General Admin updated successfully.', 'success')
        return redirect(url_for('superadmin.general_admins'))
    
    return render_template('superadmin_edit_general_admin.html', general_admin=general_admin, user=user)


@superadmin_bp.route('/general_admins/<int:admin_id>/delete', methods=['POST'])
@login_required
def delete_general_admin(admin_id):
    general_admin = GeneralAdmin.query.get_or_404(admin_id)
    user = User.query.get(general_admin.user_id)
    
    # Delete general admin profile first
    db.session.delete(general_admin)
    # Then delete the user
    db.session.delete(user)
    db.session.commit()
    
    flash('General Admin deleted successfully.', 'success')
    return redirect(url_for('superadmin.general_admins'))


# Schools overview
@superadmin_bp.route('/schools')
@login_required
def schools():
    items = School.query.order_by(School.created_at.desc()).all()
    return render_template('superadmin_schools.html', schools=items)


# List all students with details
@superadmin_bp.route('/students')
@login_required
def students():
    items = (
        Student.query.order_by(Student.created_at.desc()).all()
    )
    return render_template('superadmin_students.html', students=items)

# Export all results CSV
@superadmin_bp.route('/results/export')
@login_required
def export_results_csv():
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Result ID', 'Exam ID', 'User ID', 'Score', 'Created At'])
    for r in Result.query.order_by(Result.created_at.desc()).all():
        writer.writerow([r.id, r.exam_id, r.user_id, r.score, r.created_at])
    output.seek(0)
    now = datetime.utcnow().strftime('%Y%m%d_%H%M')
    return send_file(
        io.BytesIO(output.getvalue().encode('utf-8')),
        mimetype='text/csv',
        as_attachment=True,
        download_name=f"all_results_{now}.csv",
    )


# Payments listing and export
@superadmin_bp.route('/payments')
@login_required
def payments():
    # Join payments with students and exams for display
    rows = (
        db.session.query(Payment, Student, Exam)
        .outerjoin(Student, Payment.student_id == Student.id)
        .outerjoin(Exam, Payment.exam_id == Exam.id)
        .order_by(Payment.created_at.desc())
        .all()
    )
    return render_template('superadmin_payments.html', rows=rows)


@superadmin_bp.route('/payments/export')
@login_required
def export_payments_csv():
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        'Payment ID', 'Status', 'Amount', 'Created At',
        'Student ID', 'Student Name', 'Student Email',
        'Exam ID', 'Exam Title'
    ])
    rows = (
        db.session.query(Payment, Student, Exam)
        .outerjoin(Student, Payment.student_id == Student.id)
        .outerjoin(Exam, Payment.exam_id == Exam.id)
        .order_by(Payment.created_at.desc())
        .all()
    )
    for p, s, e in rows:
        writer.writerow([
            getattr(p, 'id', ''), getattr(p, 'status', ''), getattr(p, 'amount', ''), getattr(p, 'created_at', ''),
            getattr(s, 'id', ''), getattr(s, 'full_name', ''), getattr(getattr(s, 'user', None), 'email', '') if s else '',
            getattr(e, 'id', ''), getattr(e, 'title', ''),
        ])
    output.seek(0)
    now = datetime.utcnow().strftime('%Y%m%d_%H%M')
    return send_file(
        io.BytesIO(output.getvalue().encode('utf-8')),
        mimetype='text/csv',
        as_attachment=True,
        download_name=f"payments_{now}.csv",
    )
