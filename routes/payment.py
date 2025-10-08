from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from flask_wtf.csrf import validate_csrf
from wtforms import ValidationError
from models.resource import Resource
from models.exam import Exam
from models.payment import Payment
from models.student import Student
from extensions import db

# Blueprint ka naam ab payment_bp hai
payment_bp = Blueprint('payment', __name__, url_prefix='/payment')

@payment_bp.route('/history')
def history():
    return "Payment History Page"

@payment_bp.route('/new')
def new_payment():
    return "New Payment Page"

@payment_bp.route('/resources')
def resources():
    items = Resource.query.filter_by(active=True).order_by(Resource.created_at.desc()).all()

    # Seed a default catalog if empty so users can see example resources
    if not items:
        seed_resources = [
            {
                "title": "Workbooks",
                "description": "Class-wise Olympiad workbooks with practice questions.",
                "price_inr": 299,
                "image_url": "https://images.unsplash.com/photo-1519682337058-a94d519337bc?w=1200&q=80&auto=format&fit=crop",
            },
            {
                "title": "Previous Year Papers",
                "description": "Solved papers with detailed answers.",
                "price_inr": 199,
                "image_url": "https://images.unsplash.com/photo-1532012197267-da84d127e765?w=1200&q=80&auto=format&fit=crop",
            },
            {
                "title": "E-books",
                "description": "Instant access to digital study material.",
                "price_inr": 149,
                "image_url": "https://images.unsplash.com/photo-1513475382585-d06e58bcb0ea?w=1200&q=80&auto=format&fit=crop",
            },
            {
                "title": "Power Pack",
                "description": "Workbook + Previous Papers combo.",
                "price_inr": 449,
                "image_url": "https://images.unsplash.com/photo-1518779578993-ec3579fee39f?w=1200&q=80&auto=format&fit=crop",
            },
            {
                "title": "Monthly Practice Tests",
                "description": "Topic-wise tests with instant analytics.",
                "price_inr": 299,
                "image_url": "https://images.unsplash.com/photo-1522202176988-66273c2fd55f?w=1200&q=80&auto=format&fit=crop",
            },
            {
                "title": "Answer Keys",
                "description": "Detailed answer keys with explanations.",
                "price_inr": 99,
                "image_url": "https://images.unsplash.com/photo-1497633762265-9d179a990aa6?w=1200&q=80&auto=format&fit=crop",
            },
            {
                "title": "Olympiad Starter Kit",
                "description": "Syllabus, tips, and sample questions.",
                "price_inr": 129,
                "image_url": "https://images.unsplash.com/photo-1524995997946-a1c2e315a42f?w=1200&q=80&auto=format&fit=crop",
            },
            {
                "title": "Mock Exams Pack",
                "description": "5 full-length mock tests with scoring.",
                "price_inr": 349,
                "image_url": "https://images.unsplash.com/photo-1495446815901-a7297e633e8d?w=1200&q=80&auto=format&fit=crop",
            },
        ]

        for data in seed_resources:
            resource = Resource(
                title=data["title"],
                description=data["description"],
                price_inr=data["price_inr"],
                image_url=data["image_url"],
                buy_url="#",
                active=True,
            )
            db.session.add(resource)
        db.session.commit()
        items = Resource.query.filter_by(active=True).order_by(Resource.created_at.desc()).all()

    # Ensure specific items have relevant images
    desired_images = {
        "Power Pack": "https://images.unsplash.com/photo-1519681393784-d120267933ba?w=1200&q=80&auto=format&fit=crop",
        "E-books": "https://images.unsplash.com/photo-1517430816045-df4b7de11d1d?w=1200&q=80&auto=format&fit=crop",
    }
    updated = False
    for title, url in desired_images.items():
        res = Resource.query.filter_by(title=title).first()
        if res and res.image_url != url:
            res.image_url = url
            updated = True
    if updated:
        db.session.commit()
    return render_template('resources.html', items=items)

@payment_bp.route('/checkout/<int:exam_id>', methods=['GET'])
def checkout(exam_id):
    # Require logged-in student context; minimal check via session
    student_id = session.get('student_id')
    if not student_id:
        flash('Please login as a student to continue.', 'error')
        return redirect(url_for('auth.login'))

    exam = Exam.query.get_or_404(exam_id)
    student = Student.query.get(student_id)
    if not student:
        flash('Student profile not found.', 'error')
        return redirect(url_for('auth.login'))

    # Show a dummy checkout page
    return render_template('payment_checkout.html', exam=exam, student=student)


@payment_bp.route('/pay', methods=['POST'])
def pay_now():
    # Validate CSRF token
    try:
        validate_csrf(request.form.get('csrf_token'))
    except ValidationError:
        flash('Invalid request. Please try again.', 'error')
        return redirect(url_for('payment.resources'))
    
    student_id = session.get('student_id')
    if not student_id:
        flash('Please login as a student to continue.', 'error')
        return redirect(url_for('auth.login'))

    exam_id = int(request.form.get('exam_id'))
    amount = float(request.form.get('amount') or 0)

    # Create a dummy successful payment record
    payment = Payment(student_id=student_id, exam_id=exam_id, amount=amount, status='success')
    db.session.add(payment)
    db.session.commit()

    # Redirect to receipt page
    return redirect(url_for('payment.receipt', payment_id=payment.id))


@payment_bp.route('/receipt/<int:payment_id>')
def receipt(payment_id):
    payment = Payment.query.get_or_404(payment_id)
    exam = Exam.query.get(payment.exam_id) if payment.exam_id else None
    student = Student.query.get(payment.student_id) if payment.student_id else None
    return render_template('payment_receipt.html', payment=payment, exam=exam, student=student)
