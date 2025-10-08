from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from flask_login import login_user, logout_user, current_user
from models.user import User
from models.student import Student
from models.school import School
from models.general_admin import GeneralAdmin
from extensions import db
from sqlalchemy.exc import IntegrityError

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


# ---------------- Unified Login with Role Selection ----------------
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role')
        
        if not all([email, password, role]):
            flash('Please fill all fields.', 'error')
            return render_template('login.html')
        
        user = User.query.filter_by(email=email, role=role).first()
        
        if user and user.check_password(password):
            # Check if user is approved (except for superadmin and students)
            if role in ['general_admin', 'school'] and not user.is_approved:
                flash('Your account is pending approval. Please wait for admin approval.', 'warning')
                return render_template('login.html')
            
            login_user(user)
            session['role'] = role
            
            # Redirect based on role
            if role == 'superadmin':
                flash('Super Admin login successful!', 'success')
                return redirect(url_for('superadmin.dashboard'))
            elif role == 'general_admin':
                flash('General Admin login successful!', 'success')
                return redirect(url_for('general_admin.dashboard'))
            elif role == 'school':
                flash('School login successful!', 'success')
                return redirect(url_for('school.dashboard'))
            elif role == 'student':
                # Check if student profile exists, create if missing
                from models.student import Student
                student = Student.query.filter_by(user_id=user.id).first()
                if not student:
                    # Auto-create student profile
                    student = Student(
                        full_name=user.username,
                        class_name='10',  # Default class
                        user_id=user.id,
                        school_id=None,
                        phone='+1234567890',
                        city='Mumbai',
                        pin='400001'
                    )
                    db.session.add(student)
                    db.session.commit()
                    flash('Student profile created automatically!', 'info')
                
                # Set student session data
                session['student_id'] = student.id
                flash('Student login successful!', 'success')
                return redirect(url_for('student.dashboard'))
        else:
            flash('Invalid credentials or account not approved.', 'error')
    
    return render_template('login.html')


# ---------------- General Admin Registration ----------------
@auth_bp.route('/register_general_admin', methods=['GET', 'POST'])
def register_general_admin():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        full_name = request.form.get('full_name')
        phone = request.form.get('phone')
        organization = request.form.get('organization')
        designation = request.form.get('designation')
        
        if not all([email, password, full_name]):
            flash('Please fill all required fields.', 'error')
            return render_template('register_general_admin.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
            return render_template('register_general_admin.html')
        
        # Create user with pending approval (use email as username)
        user = User(username=email, email=email, role='general_admin', is_approved=False)
        user.set_password(password)
        
        try:
            db.session.add(user)
            db.session.commit()
            
            # Create general admin profile
            general_admin = GeneralAdmin(
                user_id=user.id,
                full_name=full_name,
                phone=phone,
                organization=organization,
                designation=designation
            )
            db.session.add(general_admin)
            db.session.commit()
            
            flash('Registration successful! Your account is pending approval from Super Admin.', 'success')
            return render_template('register_general_admin_success.html', email=email)
            
        except IntegrityError:
            db.session.rollback()
            flash('Registration failed. Please try again.', 'error')
    
    return render_template('register_general_admin.html')


# ---------------- Super Admin Login (Legacy) ----------------
@auth_bp.route('/login_admin', methods=['GET', 'POST'])
def login_admin():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email, role='superadmin').first()
        if user and user.check_password(password):
            login_user(user)
            session['role'] = 'superadmin'
            flash('Super Admin login successful!', 'success')
            return redirect(url_for('superadmin.dashboard'))
        flash('Invalid admin credentials.', 'error')
    return render_template('login_admin.html')


# ---------------- Student Login ----------------
@auth_bp.route('/login_student', methods=['GET', 'POST'])
def login_student():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email, role='student').first()
        if user and user.check_password(password):
            student = Student.query.filter_by(user_id=user.id).first()
            if not student:
                flash("Student profile not found.", "danger")
                return redirect(url_for('auth.login'))

            login_user(user)
            session['role'] = 'student'
            session['student_id'] = student.id
            flash("Login successful!", "success")
            return redirect(url_for('student.dashboard'))
        else:
            flash("Invalid credentials", "danger")
            return redirect(url_for('auth.login'))

    return render_template('login_student.html')


# ---------------- School Login ----------------
@auth_bp.route('/login_school', methods=['GET', 'POST'])
def login_school():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email, role='school').first()
        if user and user.check_password(password):
            login_user(user)
            session['role'] = 'school'

            school = School.query.filter_by(user_id=user.id).first()
            if not school:
                # Auto-create minimal school profile for this user
                school = School(name=user.username or 'My School', address='', user_id=user.id)
                try:
                    db.session.add(school)
                    db.session.commit()
                    flash('Created school profile for your account.', 'success')
                except Exception:
                    db.session.rollback()

            session['school_id'] = school.id if school else None
            flash('School login successful!', 'success')
            return redirect(url_for('school.dashboard'))
        else:
            flash('Invalid credentials. Check email/password.', 'error')
    return render_template('login_school.html')


# ---------------- Student Registration ----------------
@auth_bp.route('/register_student', methods=['GET', 'POST'])
def register_student():
    if request.method == 'POST':
        name = request.form.get('full_name')
        email = request.form.get('email')
        phone = request.form.get('phone') or None
        password = request.form.get('password')
        grade = request.form.get('class_name')
        school_name = request.form.get('school')
        city = request.form.get('city') or None
        pin = request.form.get('pin') or None

        if not (name and email and password and grade):
            flash('Name, email, password and grade are required.', 'error')
            return redirect(url_for('auth.register_student'))

        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return redirect(url_for('auth.register_student'))

        user = User(username=name, email=email, role='student')
        user.set_password(password)
        try:
            db.session.add(user)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash('Unable to create user (possible duplicate).', 'error')
            return redirect(url_for('auth.register_student'))

        student = Student(full_name=name, class_name=grade, user_id=user.id, school_id=None,
                          phone=phone, city=city, pin=pin)
        try:
            db.session.add(student)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash('Registered user but failed to create student profile.', 'error')
            return redirect(url_for('auth.login'))

        flash('Student registration successful! Please login.', 'success')
        return render_template('register_student_success.html', name=name, email=email)

    return render_template('register_student.html')


# ---------------- School Registration ----------------
@auth_bp.route('/register_school', methods=['GET', 'POST'])
def register_school():
    if request.method == 'POST':
        school_name = request.form.get('school_name')
        address = request.form.get('address')
        principal_name = request.form.get('principal_name') or None
        email = request.form.get('email')
        phone = request.form.get('phone') or None
        students = request.form.get('students') or None
        password = request.form.get('password')

        if not (school_name and email and password and address):
            flash('School name, email, password and address are required.', 'error')
            return redirect(url_for('auth.register_school'))

        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return redirect(url_for('auth.register_school'))

        # Create user with pending approval
        user = User(username=school_name, email=email, role='school', is_approved=False)
        user.set_password(password)
        try:
            db.session.add(user)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash('Unable to create user (possible duplicate).', 'error')
            return redirect(url_for('auth.register_school'))

        school = School(name=school_name, address=address, user_id=user.id)
        if principal_name:
            school.principal_name = principal_name
        if hasattr(School, 'phone') and phone:
            school.phone = phone
        if hasattr(School, 'total_students') and students:
            school.total_students = students

        try:
            db.session.add(school)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash('User created but failed to create school profile.', 'error')
            return redirect(url_for('auth.register_school'))

        flash('School registration successful! Your account is pending approval from Super Admin.', 'success')
        return render_template('register_school_success.html', school_name=school_name, email=email)

    return render_template('register_school.html')


# ---------------- Logout ----------------
@auth_bp.route('/logout')
def logout():
    session.clear()
    logout_user()
    flash('You have been logged out.', 'success')
    return redirect(url_for('home'))
