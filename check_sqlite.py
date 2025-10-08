#!/usr/bin/env python3
"""
Simple SQLite Database Checker
"""

import sqlite3
import os
from datetime import datetime

def check_sqlite_database():
    db_path = "instance/eduquest_dev.db"
    
    print("🔍 SQLITE DATABASE CHECKER")
    print("=" * 50)
    
    if not os.path.exists(db_path):
        print(f"❌ Database file not found at: {db_path}")
        return
    
    print(f"✅ Database file exists: {db_path}")
    print(f"📊 Database file size: {os.path.getsize(db_path)} bytes")
    print(f"🕒 Check time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        # Connect to database
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("\n📋 ALL TABLES:")
        print("-" * 30)
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        for table in tables:
            table_name = table[0]
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            print(f"  📊 {table_name}: {count} records")
        
        print("\n🔍 DETAILED DATA:")
        print("-" * 30)
        
        # Users
        print("\n👥 USERS:")
        cursor.execute("SELECT id, email, role, is_approved FROM users LIMIT 5")
        users = cursor.fetchall()
        for user in users:
            approved = "✅" if user[3] else "⏳"
            print(f"  ID: {user[0]}, Email: {user[1]}, Role: {user[2]}, Approved: {approved}")
        
        # Exams
        print("\n📝 EXAMS:")
        cursor.execute("SELECT id, title, subject, class_name, active, is_approved FROM exams LIMIT 5")
        exams = cursor.fetchall()
        for exam in exams:
            active = "🟢" if exam[4] else "🔴"
            approved = "✅" if exam[5] else "⏳"
            print(f"  ID: {exam[0]}, Title: {exam[1]}, Subject: {exam[2]}, Class: {exam[3]}, Active: {active}, Approved: {approved}")
        
        # Students
        print("\n👨‍🎓 STUDENTS:")
        cursor.execute("SELECT id, full_name, class_name FROM students LIMIT 5")
        students = cursor.fetchall()
        for student in students:
            print(f"  ID: {student[0]}, Name: {student[1]}, Class: {student[2]}")
        
        # General Admins
        print("\n👨‍💼 GENERAL ADMINS:")
        cursor.execute("SELECT id, full_name, organization FROM general_admins LIMIT 5")
        admins = cursor.fetchall()
        for admin in admins:
            print(f"  ID: {admin[0]}, Name: {admin[1]}, Organization: {admin[2]}")
        
        # Schools
        print("\n🏫 SCHOOLS:")
        cursor.execute("SELECT id, name, address FROM schools LIMIT 5")
        schools = cursor.fetchall()
        for school in schools:
            print(f"  ID: {school[0]}, Name: {school[1]}, Address: {school[2]}")
        
        conn.close()
        print("\n✅ Database check complete!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    check_sqlite_database()
