#!/usr/bin/env python3
"""
Create Super Admin Account
Run this script to create the initial Super Admin account for EduQuest Olympiad.
"""

from app import app
from extensions import db
from models.user import User
from models.general_admin import GeneralAdmin

def create_superadmin():
    """Create the initial Super Admin account"""
    with app.app_context():
        # Check if superadmin already exists
        existing_superadmin = User.query.filter_by(role='superadmin').first()
        if existing_superadmin:
            print("Super Admin already exists!")
            print(f"Email: {existing_superadmin.email}")
            print(f"Username: {existing_superadmin.username}")
            return

        # Create Super Admin user
        superadmin = User(
            username='superadmin',
            email='admin@eduquest.com',
            role='superadmin',
            is_approved=True  # Super admin is auto-approved
        )
        superadmin.set_password('admin123')  # Change this in production!
        
        try:
            db.session.add(superadmin)
            db.session.commit()
            
            print("✅ Super Admin created successfully!")
            print("=" * 50)
            print("SUPER ADMIN CREDENTIALS:")
            print("=" * 50)
            print(f"Email: admin@eduquest.com")
            print(f"Password: admin123")
            print(f"Role: Super Admin")
            print("=" * 50)
            print("⚠️  IMPORTANT: Change the password after first login!")
            print("=" * 50)
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Error creating Super Admin: {e}")

def create_sample_data():
    """Create sample data for testing"""
    with app.app_context():
        try:
            # Create a sample General Admin (pending approval)
            general_admin_user = User(
                username='john_doe',
                email='john@example.com',
                role='general_admin',
                is_approved=False
            )
            general_admin_user.set_password('password123')
            db.session.add(general_admin_user)
            db.session.commit()
            
            # Create General Admin profile
            general_admin = GeneralAdmin(
                user_id=general_admin_user.id,
                full_name='John Doe',
                phone='+1234567890',
                organization='Education Corp',
                designation='Exam Coordinator'
            )
            db.session.add(general_admin)
            db.session.commit()
            
            print("✅ Sample General Admin created (pending approval)")
            print(f"Email: john@example.com")
            print(f"Password: password123")
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Error creating sample data: {e}")

if __name__ == '__main__':
    print("🚀 EduQuest Olympiad - Super Admin Setup")
    print("=" * 50)
    
    # Create Super Admin
    create_superadmin()
    
    # Create sample data
    print("\n📊 Creating sample data...")
    create_sample_data()
    
    print("\n🎉 Setup complete!")
    print("\nNext steps:")
    print("1. Run: flask db upgrade")
    print("2. Start the application: python app.py")
    print("3. Login as Super Admin to approve requests")
