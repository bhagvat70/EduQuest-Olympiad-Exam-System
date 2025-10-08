# MySQL Database Setup and Checking Guide

## Step 1: Install MySQL
1. Download MySQL from: https://dev.mysql.com/downloads/mysql/
2. Install MySQL Server
3. Set root password during installation

## Step 2: Start MySQL Service
```cmd
# Start MySQL service
net start mysql

# Or if using MySQL 8.0+
net start mysql80
```

## Step 3: Connect to MySQL
```cmd
mysql -u root -p
# Enter your root password when prompted
```

## Step 4: Create Database
```sql
CREATE DATABASE eduquest_olympiad;
USE eduquest_olympiad;
```

## Step 5: Check All Tables
```sql
-- List all tables
SHOW TABLES;

-- Check table structure
DESCRIBE users;
DESCRIBE exams;
DESCRIBE students;
DESCRIBE general_admins;
DESCRIBE schools;
```

## Step 6: View Data from Tables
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

## Step 7: Count Records in Each Table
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

## Step 8: Detailed Queries
```sql
-- Users with their roles
SELECT id, email, role, is_approved, created_at FROM users ORDER BY created_at DESC;

-- Exams with approval status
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

## Step 9: Exit MySQL
```sql
EXIT;
```

## Step 10: Stop MySQL Service (if needed)
```cmd
net stop mysql
```

## Configuration Changes for MySQL
If you want to switch from SQLite to MySQL, update your `config.py`:

```python
# For MySQL
SQLALCHEMY_DATABASE_URI = 'mysql://username:password@localhost/eduquest_olympiad'

# Example:
SQLALCHEMY_DATABASE_URI = 'mysql://root:yourpassword@localhost/eduquest_olympiad'
```

## Install MySQL Python Driver
```cmd
pip install PyMySQL
# or
pip install mysql-connector-python
```
