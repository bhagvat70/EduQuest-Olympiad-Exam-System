# 📊 Database Checking Guide - Step by Step

## 🎯 Your Current Database: SQLite

Your project uses **SQLite** database (not MySQL). Here are all the methods to check your database:

---

## **Method 1: Using Python Script (Easiest & Recommended)**

### Step 1: Open Command Prompt
```cmd
cd C:\eduquest_olympiad_exam
```

### Step 2: Run the Database Checker
```cmd
.\venv\Scripts\python.exe check_sqlite.py
```

### Step 3: View Results
You'll see:
- ✅ Database file location and size
- 📊 Record counts for all tables
- 👥 User details with roles and approval status
- 📝 Exam information with active/approved status
- 👨‍🎓 Student information
- 👨‍💼 General admin details
- 🏫 School information

---

## **Method 2: Using SQLite Command Line**

### Step 1: Install SQLite (if not installed)
Download from: https://www.sqlite.org/download.html

### Step 2: Open Command Prompt
```cmd
cd C:\eduquest_olympiad_exam
```

### Step 3: Open SQLite Database
```cmd
sqlite3 instance\eduquest_dev.db
```

### Step 4: List All Tables
```sql
.tables
```

### Step 5: Check Table Structure
```sql
.schema users
.schema exams
.schema students
.schema general_admins
.schema schools
```

### Step 6: View Data from Tables
```sql
-- View all users
SELECT * FROM users;

-- View all exams
SELECT * FROM exams;

-- View all students
SELECT * FROM students;

-- View all general admins
SELECT * FROM general_admins;

-- View all schools
SELECT * FROM schools;
```

### Step 7: Count Records in Each Table
```sql
SELECT 'users' as table_name, COUNT(*) as count FROM users
UNION ALL
SELECT 'exams', COUNT(*) FROM exams
UNION ALL
SELECT 'students', COUNT(*) FROM students
UNION ALL
SELECT 'general_admins', COUNT(*) FROM general_admins
UNION ALL
SELECT 'schools', COUNT(*) FROM schools
UNION ALL
SELECT 'payments', COUNT(*) FROM payments
UNION ALL
SELECT 'questions', COUNT(*) FROM questions
UNION ALL
SELECT 'resources', COUNT(*) FROM resources;
```

### Step 8: Detailed Queries
```sql
-- Users with their roles and approval status
SELECT id, email, role, is_approved, created_at FROM users ORDER BY created_at DESC;

-- Exams with approval and active status
SELECT id, title, subject, class_name, active, is_approved, created_at FROM exams ORDER BY created_at DESC;

-- Students with their class information
SELECT s.id, s.full_name, s.class_name, u.email, s.created_at 
FROM students s 
JOIN users u ON s.user_id = u.id 
ORDER BY s.created_at DESC;

-- General Admins with organization details
SELECT ga.id, ga.full_name, ga.organization, ga.designation, u.email, ga.created_at
FROM general_admins ga
JOIN users u ON ga.user_id = u.id
ORDER BY ga.created_at DESC;
```

### Step 9: Exit SQLite
```sql
.quit
```

---

## **Method 3: Using SQLite Browser (GUI Tool)**

### Step 1: Download SQLite Browser
Download from: https://sqlitebrowser.org/

### Step 2: Open Database
1. Open SQLite Browser
2. Click "Open Database"
3. Navigate to: `C:\eduquest_olympiad_exam\instance\eduquest_dev.db`
4. Click "Open"

### Step 3: Browse Data
1. Click on "Browse Data" tab
2. Select any table from the dropdown
3. View all records in a table format

### Step 4: Execute SQL
1. Click on "Execute SQL" tab
2. Write your SQL queries
3. Click "Execute" to run queries

---

## **Method 4: If You Want to Switch to MySQL**

### Step 1: Install MySQL
1. Download MySQL from: https://dev.mysql.com/downloads/mysql/
2. Install MySQL Server
3. Set root password during installation

### Step 2: Start MySQL Service
```cmd
net start mysql
```

### Step 3: Connect to MySQL
```cmd
mysql -u root -p
# Enter your root password when prompted
```

### Step 4: Create Database
```sql
CREATE DATABASE eduquest_olympiad;
USE eduquest_olympiad;
```

### Step 5: Update Configuration
Edit `config.py`:
```python
SQLALCHEMY_DATABASE_URI = 'mysql://root:yourpassword@localhost/eduquest_olympiad'
```

### Step 6: Install MySQL Driver
```cmd
pip install PyMySQL
```

### Step 7: Run Migrations
```cmd
.\venv\Scripts\python.exe -m flask db upgrade
```

---

## **📊 Current Database Status (From Your System)**

Based on the latest check:

### **Tables and Record Counts:**
- 📊 **users**: 11 records
- 📊 **exams**: 2 records  
- 📊 **students**: 4 records
- 📊 **general_admins**: 3 records
- 📊 **schools**: 3 records
- 📊 **payments**: 1 records
- 📊 **questions**: 2 records
- 📊 **resources**: 8 records
- 📊 **attempts**: 1 records
- 📊 **results**: 1 records

### **Sample Data:**
- **Users**: Super admin, general admins, schools, students
- **Exams**: 2 active and approved exams (math and science)
- **Students**: 4 students in classes 10 and 12
- **General Admins**: 3 admins from different organizations
- **Schools**: 3 schools with addresses

---

## **🚀 Quick Commands Summary**

```cmd
# Method 1: Python Script (Recommended)
cd C:\eduquest_olympiad_exam
.\venv\Scripts\python.exe check_sqlite.py

# Method 2: SQLite Command Line
cd C:\eduquest_olympiad_exam
sqlite3 instance\eduquest_dev.db
.tables
SELECT * FROM users;
.quit

# Method 3: Check database file
dir instance\eduquest_dev.db
```

---

## **✅ Verification Checklist**

- [ ] Database file exists at `instance/eduquest_dev.db`
- [ ] Database size is reasonable (86KB currently)
- [ ] All tables are present (15 tables)
- [ ] Users table has records (11 users)
- [ ] Exams table has records (2 exams)
- [ ] Students table has records (4 students)
- [ ] Data is being saved correctly
- [ ] No errors in database operations

Your database is working perfectly! 🎉
