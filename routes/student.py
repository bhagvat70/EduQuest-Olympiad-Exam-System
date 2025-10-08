from flask import Blueprint, render_template, session, redirect, url_for, flash, request, send_file, make_response
from flask_login import login_required, current_user
from flask_wtf.csrf import validate_csrf
from wtforms import ValidationError
from extensions import db
from models.payment import Payment
from models.student import Student
from models.attempt import Attempt
from models.exam import Exam
from models.question import Question
from models.result import Result
from datetime import datetime
import json as json_lib
import json
import io
import csv

student_bp = Blueprint('student', __name__, url_prefix='/student')


def require_student_login():
    if not current_user.is_authenticated or session.get('role') != 'student':
        flash("Please login as a student to access this page.", "warning")
        return False
    return True


@student_bp.route('/dashboard')
@login_required
def dashboard():
    if not require_student_login():
        return redirect(url_for('auth.login'))

    student_id = session.get('student_id')
    student = Student.query.get(student_id)
    if not student:
        flash("Student profile not found.", "danger")
        return redirect(url_for('auth.login'))

    # Filter by class_name if exam has it set - only show approved and active exams
    exam_q = Exam.query.filter(Exam.active == True, Exam.is_approved == True)
    if getattr(student, 'class_name', None):
        # Handle comma-separated class names in exams
        exam_q = exam_q.filter(
            (Exam.class_name == None) | 
            (Exam.class_name == student.class_name) |
            (Exam.class_name.like(f'%{student.class_name}%'))
        )
    upcoming_exams = exam_q.order_by(Exam.date.asc()).limit(10).all()
    past_exams = Exam.query.filter(Exam.active == False).order_by(Exam.date.desc()).limit(10).all()
    completed_attempts = Attempt.query.filter_by(student_id=student_id, status='Completed').order_by(Attempt.submitted_at.desc()).all()

    attempted_exam_ids = [a.exam_id for a in completed_attempts]
    active_exams_q = Exam.query.filter(Exam.active == True, Exam.is_approved == True)
    if getattr(student, 'class_name', None):
        # Handle comma-separated class names in exams
        active_exams_q = active_exams_q.filter(
            (Exam.class_name == None) | 
            (Exam.class_name == student.class_name) |
            (Exam.class_name.like(f'%{student.class_name}%'))
        )
    if attempted_exam_ids:
        pending_active_exams = active_exams_q.filter(~Exam.id.in_(attempted_exam_ids)).all()
    else:
        pending_active_exams = active_exams_q.all()

    return render_template(
        'student_dashboard.html',
        student_name=student.full_name,
        student_email=student.user.email,
        upcoming_exams=upcoming_exams,
        past_exams=past_exams,
        completed_attempts=completed_attempts,
        pending_active_exams=pending_active_exams,
    )


@student_bp.route('/register')
@login_required
def register():
    if not require_student_login():
        return redirect(url_for('auth.login'))
    active_exams = Exam.query.filter(Exam.active == True, Exam.is_approved == True).order_by(Exam.date.asc()).all()
    return render_template('student_register.html', exams=active_exams)


@student_bp.route('/exam/<int:exam_id>/start')
@login_required
def start_exam(exam_id):
    if not require_student_login():
        return redirect(url_for('auth.login'))

    exam = Exam.query.get_or_404(exam_id)
    student_id = session.get('student_id')

    # Gate by successful payment (if price > 0)
    if (getattr(exam, 'price_inr', 0) or 0) > 0:
        paid = Payment.query.filter_by(student_id=student_id, exam_id=exam_id, status='success').first()
        if not paid:
            flash('Please complete payment to start this exam.', 'warning')
            return redirect(url_for('payment.checkout', exam_id=exam_id))

    attempt = Attempt.query.filter_by(student_id=student_id, exam_id=exam_id).first()
    if not attempt:
        attempt = Attempt(student_id=student_id, exam_id=exam_id, status='In Progress')
        db.session.add(attempt)
        db.session.commit()

    return render_template('exam_start.html', exam=exam)


@student_bp.route('/exam/<int:exam_id>/submit', methods=['POST'])
@login_required
def submit_exam(exam_id):
    # Validate CSRF token
    try:
        validate_csrf(request.form.get('csrf_token'))
    except ValidationError:
        flash('Invalid request. Please try again.', 'error')
        return redirect(url_for('student.dashboard'))
    
    if not require_student_login():
        return redirect(url_for('auth.login'))

    exam = Exam.query.get_or_404(exam_id)
    student_id = session.get('student_id')

    attempt = Attempt.query.filter_by(student_id=student_id, exam_id=exam_id).first()
    if not attempt:
        attempt = Attempt(student_id=student_id, exam_id=exam_id)
        db.session.add(attempt)

    score = 0.0
    answers = {}
    for q in exam.questions:
        key = f"q{q.id}"
        value = request.form.get(key)
        answers[str(q.id)] = value
        if q.question_type == 'mcq' and value:
            # Direct comparison with correct_option (A/B/C/D)
            if value.upper() == (q.correct_option or '').upper():
                score += q.marks

    attempt.score = score
    attempt.status = 'Completed'
    attempt.submitted_at = datetime.utcnow()
    db.session.commit()

    result = Result(exam_id=exam.id, user_id=current_user.id, answers_json=json.dumps(answers), score=score)
    db.session.add(result)
    db.session.commit()

    total_marks = exam.total_marks or 0
    flash(f'Exam submitted! You scored {score} out of {total_marks}.', 'success')
    return redirect(url_for('student.result', exam_id=exam.id))


@student_bp.route('/result/<int:exam_id>')
@login_required
def result(exam_id):
    if not require_student_login():
        return redirect(url_for('auth.login'))

    student_id = session.get('student_id')
    # Fetch attempt; allow viewing even if still in progress to show live timer
    attempt = Attempt.query.filter_by(student_id=student_id, exam_id=exam_id).order_by(Attempt.id.desc()).first()
    if not attempt:
        flash("Attempt not found for this exam.", "warning")
        return redirect(url_for('student.dashboard'))

    exam = Exam.query.get_or_404(exam_id)
    marks_obtained = attempt.score or 0.0
    percentage = round((marks_obtained / (exam.total_marks or 1)) * 100, 2)

    # Compute countdown end time if attempt in progress
    end_time_iso = None
    if getattr(attempt, 'status', '') != 'Completed':
        duration_minutes = exam.duration_minutes or 60
        # Attempt may not have started_at persisted beyond default; use started_at
        started_at = attempt.started_at
        if started_at:
            from datetime import timedelta
            end_time = started_at + timedelta(minutes=duration_minutes)
            # ISO string for JS Date constructor
            end_time_iso = end_time.strftime('%Y-%m-%dT%H:%M:%SZ')

    # Build student performance breakdown from latest Result if exists
    breakdown = { 'Correct': 0, 'Incorrect': 0, 'Unanswered': 0 }
    res = Result.query.filter_by(exam_id=exam_id, user_id=current_user.id).order_by(Result.created_at.desc()).first()
    if res and res.answers_json:
        try:
            answers = json.loads(res.answers_json)
        except Exception:
            answers = {}
        questions = exam.questions
        for q in questions:
            ans = answers.get(str(q.id))
            if not ans:
                breakdown['Unanswered'] += 1
            else:
                # For MCQ, direct comparison with correct_option (A/B/C/D)
                if q.question_type == 'mcq':
                    if ans.upper() == (q.correct_option or '').upper():
                        breakdown['Correct'] += 1
                    else:
                        breakdown['Incorrect'] += 1
                else:
                    # Non-MCQ treated as unanswered for now
                    breakdown['Unanswered'] += 1

    return render_template(
        'student_result.html',
        exam=exam,
        attempt=attempt,
        marks_obtained=marks_obtained,
        percentage=percentage,
        end_time_iso=end_time_iso,
        breakdown=breakdown,
    )


@student_bp.route('/certificate/<int:exam_id>', methods=['GET', 'POST'])
@login_required
def download_certificate(exam_id):
    if not require_student_login():
        return redirect(url_for('auth.login'))

    exam = Exam.query.get_or_404(exam_id)
    student_id = session.get('student_id')
    attempt = Attempt.query.filter_by(student_id=student_id, exam_id=exam_id, status='Completed').first()
    if not attempt:
        flash("You need to complete this exam to download the certificate.", "warning")
        return redirect(url_for('student.register'))

    result = Result.query.filter_by(exam_id=exam_id, user_id=current_user.id).order_by(Result.created_at.desc()).first()
    if not result:
        flash("Result not found for this exam.", "danger")
        return redirect(url_for('student.dashboard'))

    # Parse feedback JSON to check for stored certificate name
    cert_name = None
    try:
        if result.feedback:
            meta = json_lib.loads(result.feedback)
            cert_name = meta.get('certificate_name')
    except Exception:
        cert_name = None

    if request.method == 'POST':
        if cert_name:
            flash('Certificate name is already set and cannot be changed.', 'warning')
            return redirect(url_for('student.download_certificate', exam_id=exam_id))
        name_input = (request.form.get('certificate_name') or '').strip()
        if not name_input:
            flash('Please provide a valid name for the certificate.', 'error')
            return render_template('certificate_name_form.html', exam=exam)
        # Persist name in feedback JSON for one-time lock
        new_meta = {}
        try:
            if result.feedback:
                new_meta = json_lib.loads(result.feedback)
        except Exception:
            new_meta = {}
        new_meta['certificate_name'] = name_input
        result.feedback = json_lib.dumps(new_meta)
        db.session.commit()
        cert_name = name_input

    if not cert_name:
        # Show name capture form
        return render_template('certificate_name_form.html', exam=exam)

    # Render printable certificate page (one-click print/download in browser)
    response = make_response(render_template('certificate.html', exam=exam, attempt=attempt, certificate_name=cert_name, student_username=current_user.username))
    return response


@student_bp.route('/results/export')
@login_required
def export_results_csv():
    if not require_student_login():
        return redirect(url_for('auth.login'))

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Exam ID', 'Title', 'Score', 'Date'])

    student_id = session.get('student_id')
    attempts = Attempt.query.filter_by(student_id=student_id, status='Completed').all()
    for a in attempts:
        exam = Exam.query.get(a.exam_id)
        writer.writerow([a.exam_id, exam.title if exam else '', a.score, a.submitted_at or a.started_at])

    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode('utf-8')),
        mimetype='text/csv',
        as_attachment=True,
        download_name='my_results.csv',
    )


@student_bp.route('/logout')
@login_required
def logout():
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('auth.login'))
