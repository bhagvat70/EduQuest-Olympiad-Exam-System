# EduQuest Olympiad - Flask Web Application

A comprehensive Flask web application for managing Olympiad exams with role-based access control and approval workflows.

## 🏗️ Architecture

### Roles
1. **Super Admin** - Platform administrator with full control
2. **General Admin** - Creates and manages exams (requires approval)
3. **School** - Manages students and enrollments (requires approval)
4. **Student** - Takes exams and views results

### Key Features
- **Role-based Authentication** with Flask-Login
- **Approval Workflows** for General Admins and Schools
- **Exam Management** with Super Admin approval
- **CSRF Protection** with Flask-WTF
- **Database Migrations** with Flask-Migrate
- **Bootstrap 5 UI** for modern interface

## 📁 Project Structure

```
eduquest_olympiad_exam/
├── app.py                          # Main Flask application
├── config.py                       # Configuration settings
├── extensions.py                   # Flask extensions
├── requirements.txt                # Python dependencies
├── create_superadmin.py            # Seed data script
├── models/                         # SQLAlchemy models
│   ├── __init__.py
│   ├── user.py                     # User model with roles
│   ├── general_admin.py            # General Admin profile
│   ├── school.py                   # School model
│   ├── student.py                  # Student model
│   ├── exam.py                     # Exam model with approval
│   ├── question.py                 # Question model
│   ├── result.py                   # Result model
│   ├── payment.py                  # Payment model
│   └── ...
├── routes/                         # Blueprint routes
│   ├── __init__.py
│   ├── auth.py                     # Authentication routes
│   ├── superadmin.py               # Super Admin routes
│   ├── general_admin.py            # General Admin routes
│   ├── school.py                   # School routes
│   ├── student.py                  # Student routes
│   └── ...
├── templates/                      # Jinja2 templates
│   ├── login.html                  # Unified login page
│   ├── register_general_admin.html
│   ├── superadmin_dashboard.html
│   ├── superadmin_approvals.html
│   ├── general_admin_dashboard.html
│   └── ...
├── static/                         # Static files
│   └── images/
└── migrations/                     # Database migrations
```

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Environment Variables
```bash
# Optional: Set custom database URL
export DATABASE_URL="sqlite:///eduquest_dev.db"
export SECRET_KEY="your-secret-key-here"
```

### 3. Initialize Database
```bash
# Create migrations
flask db init

# Generate migration
flask db migrate -m "Initial migration"

# Apply migrations
flask db upgrade
```

### 4. Create Super Admin
```bash
python create_superadmin.py
```

### 5. Run Application
```bash
python app.py
```

### 6. Access Application
- **URL**: http://127.0.0.1:5000
- **Super Admin Login**: admin@eduquest.com / admin123

## 🔐 Authentication Flow

### Login Process
1. **Unified Login Page** (`/auth/login`)
   - Role selection dropdown (Super Admin, General Admin, School, Student)
   - Email and password authentication
   - Approval status checking

### Registration Process
1. **General Admin Registration** (`/auth/register_general_admin`)
   - Creates user with `is_approved=False`
   - Requires Super Admin approval
   - Cannot login until approved

2. **School Registration** (`/auth/register_school`)
   - Creates user with `is_approved=False`
   - Requires Super Admin approval
   - Cannot login until approved

3. **Student Registration** (`/auth/register_student`)
   - Auto-approved (no approval needed)
   - Can login immediately

## 👑 Super Admin Features

### Dashboard (`/superadmin/dashboard`)
- **Statistics**: Schools, General Admins, Exams, Users
- **Pending Approvals**: Quick overview
- **Recent Activity**: Latest exams and activities

### Approvals (`/superadmin/approvals`)
- **General Admin Approvals**: Approve/reject General Admin requests
- **School Approvals**: Approve/reject School requests
- **Exam Approvals**: Approve/reject Exam requests

### Management
- **View All Schools**: Complete school listing
- **View All Students**: Complete student listing
- **View All Payments**: Payment history and details
- **Export Data**: CSV exports for analysis

## 🎯 General Admin Features

### Dashboard (`/general_admin/dashboard`)
- **Personal Statistics**: My exams, schools, students, payments
- **Quick Actions**: Create exam, manage exams, view schools, export results
- **Recent Exams**: My created exams with status

### Exam Management
- **Create Exam** (`/general_admin/exams/create`)
  - Exam details (title, subject, duration, marks, price)
  - Automatically sent to Super Admin for approval
  - Cannot be activated until approved

- **Manage Questions** (`/general_admin/exams/<id>/questions`)
  - Add MCQ questions with options
  - Set correct answers and marks
  - Delete questions

### Data Access
- **View Schools**: All registered schools
- **View Students**: All registered students
- **Payment Details**: All payment transactions
- **Export Results**: CSV export of all exam results

## 🏫 School Features

### Dashboard (`/school/dashboard`)
- **School Statistics**: Students, exams, results
- **Student Management**: Add, edit, delete students
- **Exam Management**: Create and manage exams
- **Results Overview**: Student performance analytics

## 👨‍🎓 Student Features

### Dashboard (`/student/dashboard`)
- **Available Exams**: Approved and active exams
- **Exam History**: Past attempts and results
- **Certificates**: Download exam certificates
- **Performance**: Detailed analytics

## 🔄 Approval Workflows

### General Admin Approval
1. **Registration**: General Admin registers with details
2. **Pending Status**: Account created with `is_approved=False`
3. **Super Admin Review**: Super Admin reviews application
4. **Approval/Rejection**: Super Admin approves or rejects
5. **Access Granted**: Approved General Admins can login

### School Approval
1. **Registration**: School registers with details
2. **Pending Status**: Account created with `is_approved=False`
3. **Super Admin Review**: Super Admin reviews application
4. **Approval/Rejection**: Super Admin approves or rejects
5. **Access Granted**: Approved Schools can login

### Exam Approval
1. **Creation**: General Admin creates exam
2. **Pending Status**: Exam created with `is_approved=False`
3. **Super Admin Review**: Super Admin reviews exam
4. **Approval/Activation**: Super Admin approves and activates
5. **Student Access**: Students can now see and attempt exam

## 🛡️ Security Features

- **CSRF Protection**: All forms protected with CSRF tokens
- **Role-based Access**: Strict role checking on all routes
- **Password Hashing**: Secure password storage with Werkzeug
- **Session Management**: Flask-Login session handling
- **Foreign Key Constraints**: Database integrity enforcement

## 📊 Database Models

### Core Models
- **User**: Central user model with roles and approval status
- **GeneralAdmin**: Extended profile for General Admins
- **School**: School information and settings
- **Student**: Student profile and academic details
- **Exam**: Exam details with approval workflow
- **Question**: MCQ questions with options and answers
- **Result**: Exam results and performance data
- **Payment**: Payment transactions and status

### Key Relationships
- User → GeneralAdmin (One-to-One)
- User → School (One-to-One)
- User → Student (One-to-One)
- GeneralAdmin → Exam (One-to-Many)
- Exam → Question (One-to-Many)
- Exam → Result (One-to-Many)

## 🎨 UI/UX Features

- **Bootstrap 5**: Modern, responsive design
- **Role-based Navigation**: Different menus for each role
- **Flash Messages**: User feedback for all actions
- **Responsive Design**: Mobile-friendly interface
- **Intuitive Workflows**: Clear user journeys

## 🔧 Configuration

### Environment Variables
```bash
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///eduquest_dev.db
```

### Database Options
- **SQLite**: Default for development
- **MySQL**: Production database
- **PostgreSQL**: Alternative production database

## 📝 API Endpoints

### Authentication
- `GET /auth/login` - Login page
- `POST /auth/login` - Process login
- `GET /auth/register_general_admin` - General Admin registration
- `POST /auth/register_general_admin` - Process registration

### Super Admin
- `GET /superadmin/dashboard` - Dashboard
- `GET /superadmin/approvals` - Approvals page
- `POST /superadmin/approve_general_admin/<id>` - Approve General Admin
- `POST /superadmin/approve_school/<id>` - Approve School
- `POST /superadmin/approve_exam/<id>` - Approve Exam

### General Admin
- `GET /general_admin/dashboard` - Dashboard
- `GET /general_admin/exams` - List exams
- `GET /general_admin/exams/create` - Create exam form
- `POST /general_admin/exams/create` - Process exam creation

## 🚀 Deployment

### Production Setup
1. **Set Environment Variables**
2. **Configure Database** (MySQL/PostgreSQL)
3. **Run Migrations**: `flask db upgrade`
4. **Create Super Admin**: `python create_superadmin.py`
5. **Configure Web Server** (Nginx + Gunicorn)
6. **Set up SSL** for HTTPS

### Docker Deployment
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app"]
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Make changes
4. Add tests
5. Submit pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Contact the development team
- Check the documentation

---

**EduQuest Olympiad** - Empowering education through technology! 🎓✨
