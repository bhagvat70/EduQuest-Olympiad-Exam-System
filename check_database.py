#!/usr/bin/env python3
"""
Database Check Script - Verify all data is being saved correctly
"""

import sys
import os
from datetime import datetime

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db
from models.user import User
from models.general_admin import GeneralAdmin
from models.exam import Exam
from models.student import Student
from models.school import School
from models.payment import Payment
from models.question import Question
from models.resource import Resource
from models.attempt import Attempt
from models.result import Result

def check_database_data():
    with app.app_context():
        print("🔍 DATABASE DATA VERIFICATION")
        print("=" * 60)
        
        try:
            # Check if the database file exists
            db_path = app.config.get('SQLALCHEMY_DATABASE_URI', '').replace('sqlite:///', '')
            if not os.path.exists(db_path):
                # Try with instance/ prefix
                db_path = f"instance/{db_path}"
                if not os.path.exists(db_path):
                    print(f"❌ Database file not found at: {db_path}")
                    return

            print(f"✅ Database file exists: {db_path}")
            print(f"📊 Database file size: {os.path.getsize(db_path)} bytes")
            print(f"🕒 Check time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

            print("\n📋 DATA COUNTS:")
            print("-" * 40)
            
            # Models to check
            models_to_check = [
                (User, "Users"),
                (GeneralAdmin, "General Admins"),
                (Exam, "Exams"),
                (Student, "Students"),
                (School, "Schools"),
                (Payment, "Payments"),
                (Question, "Questions"),
                (Resource, "Resources"),
                (Attempt, "Attempts"),
                (Result, "Results")
            ]

            total_records = 0
            for model, name in models_to_check:
                try:
                    count = db.session.query(model).count()
                    total_records += count
                    status = "✅" if count > 0 else "⚠️"
                    print(f"  {status} {name}: {count} records")
                except Exception as e:
                    print(f"  ❌ Error checking {name}: {e}")

            print(f"\n📊 Total Records: {total_records}")

            print("\n🔍 DETAILED DATA ANALYSIS:")
            print("-" * 40)

            # Users Analysis
            print("\n👥 USERS:")
            users = User.query.all()
            if users:
                for user in users:
                    role_emoji = {"superadmin": "👑", "general_admin": "👨‍💼", "school": "🏫", "student": "👨‍🎓"}.get(user.role, "❓")
                    approved_status = "✅" if user.is_approved else "⏳"
                    print(f"  {role_emoji} ID: {user.id}, Email: {user.email}, Role: {user.role}, Approved: {approved_status}")
            else:
                print("  ⚠️ No users found.")

            # Exams Analysis
            print("\n📝 EXAMS:")
            exams = Exam.query.all()
            if exams:
                for exam in exams:
                    active_status = "🟢" if exam.active else "🔴"
                    approved_status = "✅" if exam.is_approved else "⏳"
                    date_str = exam.date.strftime('%Y-%m-%d') if exam.date else "Not set"
                    print(f"  📋 ID: {exam.id}, Title: {exam.title}")
                    print(f"      Subject: {exam.subject}, Class: {exam.class_name}")
                    print(f"      Date: {date_str}, Marks: {exam.total_marks}, Duration: {exam.duration_minutes}min")
                    print(f"      Price: ₹{exam.price_inr}, Active: {active_status}, Approved: {approved_status}")
                    print()
            else:
                print("  ⚠️ No exams found.")

            # General Admins Analysis
            print("\n👨‍💼 GENERAL ADMINS:")
            general_admins = GeneralAdmin.query.all()
            if general_admins:
                for ga in general_admins:
                    user = User.query.get(ga.user_id)
                    print(f"  👤 ID: {ga.id}, Name: {ga.full_name}")
                    print(f"      Organization: {ga.organization}, Designation: {ga.designation}")
                    print(f"      Email: {user.email if user else 'N/A'}")
                    print(f"      Phone: {ga.phone}, Created: {ga.created_at.strftime('%Y-%m-%d %H:%M')}")
                    print()
            else:
                print("  ⚠️ No general admins found.")

            # Students Analysis
            print("\n👨‍🎓 STUDENTS:")
            students = Student.query.all()
            if students:
                for student in students:
                    user = User.query.get(student.user_id)
                    print(f"  🎓 ID: {student.id}, Name: {student.full_name}")
                    print(f"      Class: {student.class_name}, Email: {user.email if user else 'N/A'}")
                    print(f"      Phone: {student.phone}, Created: {student.created_at.strftime('%Y-%m-%d %H:%M')}")
                    print()
            else:
                print("  ⚠️ No students found.")

            # Schools Analysis
            print("\n🏫 SCHOOLS:")
            schools = School.query.all()
            if schools:
                for school in schools:
                    user = User.query.get(school.user_id)
                    print(f"  🏫 ID: {school.id}, Name: {school.school_name}")
                    print(f"      Address: {school.address}, Email: {user.email if user else 'N/A'}")
                    print(f"      Phone: {school.phone}, Created: {school.created_at.strftime('%Y-%m-%d %H:%M')}")
                    print()
            else:
                print("  ⚠️ No schools found.")

            # Resources Analysis
            print("\n📚 RESOURCES:")
            resources = Resource.query.all()
            if resources:
                for resource in resources:
                    active_status = "🟢" if resource.active else "🔴"
                    print(f"  📖 ID: {resource.id}, Title: {resource.title}")
                    print(f"      Price: ₹{resource.price_inr}, Active: {active_status}")
                    print(f"      Description: {resource.description[:50]}...")
                    print()
            else:
                print("  ⚠️ No resources found.")

            # Recent Activity
            print("\n📈 RECENT ACTIVITY:")
            print("-" * 40)
            
            # Recent exams
            recent_exams = Exam.query.order_by(Exam.created_at.desc()).limit(3).all()
            if recent_exams:
                print("  📝 Recent Exams:")
                for exam in recent_exams:
                    print(f"    • {exam.title} (Created: {exam.created_at.strftime('%Y-%m-%d %H:%M')})")
            
            # Recent users
            recent_users = User.query.order_by(User.created_at.desc()).limit(3).all()
            if recent_users:
                print("  👥 Recent Users:")
                for user in recent_users:
                    print(f"    • {user.email} ({user.role}) - {user.created_at.strftime('%Y-%m-%d %H:%M')}")

            print("\n✅ DATABASE CHECK COMPLETE!")
            print("=" * 60)

        except Exception as e:
            print(f"❌ An error occurred during database check: {e}")
            import traceback
            traceback.print_exc()

if __name__ == '__main__':
    check_database_data()
