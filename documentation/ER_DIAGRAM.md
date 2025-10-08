# ER DIAGRAM - EduQuest Olympiad Exam System

## Entity Relationship Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                     EDUQUEST OLYMPIAD EXAM SYSTEM                           │
│                          ER DIAGRAM (Complete)                              │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────┐
│     USERS       │
├─────────────────┤
│ PK id           │
│    username     │──┐
│    email        │  │
│    password_hash│  │
│    role         │  │
│    is_approved  │  │
│    created_at   │  │
│    updated_at   │  │
└─────────────────┘  │
                     │ 1
                     │
        ┌────────────┼────────────┬──────────────┐
        │            │            │              │
        │ 1          │ 1          │ 1            │ 1
        │            │            │              │
┌───────▼────────┐   │   ┌────────▼────────┐    │
│    STUDENTS    │   │   │    SCHOOLS      │    │
├────────────────┤   │   ├─────────────────┤    │
│ PK id          │   │   │ PK id           │    │
│ FK user_id     │───┘   │ FK user_id      │────┘
│ FK school_id   │───┐   │    name         │
│    full_name   │   │   │    address      │
│    class_name  │   │   │ principal_name  │
│    phone       │   │   │    created_at   │
│    city        │   │   │    updated_at   │
│    pin         │   │   └─────────────────┘
│    created_at  │   │            │
│    updated_at  │   │            │ 1
└────────────────┘   │            │
        │            │            │
        │ 1          │ 1          │
        │            │            │
        │            └────────────┘
        │
        │
        ├────────────────┬──────────────┬───────────────┐
        │ M              │ M            │ M             │
        │                │              │               │
┌───────▼────────┐ ┌─────▼──────┐ ┌────▼────────┐ ┌───▼─────────┐
│ REGISTRATIONS  │ │  ATTEMPTS  │ │  PAYMENTS   │ │   RESULTS   │
├────────────────┤ ├────────────┤ ├─────────────┤ ├─────────────┤
│ PK id          │ │ PK id      │ │ PK id       │ │ PK id       │
│ FK student_id  │ │FK student_id│ │FK student_id││ FK user_id │
│ FK exam_id     │ │ FK exam_id │ │ FK exam_id  │ │ FK exam_id  │
│    fee_paid    │ │ started_at │ │ FK school_id│ │ answers_json│
│ registration   │ │submitted_at│ │    amount   │ │    score    │
│    _date       │ │    score   │ │    status   │ │  feedback   │
└────────────────┘ │    status  │ │ created_at  │ │ created_at  │
        │          └────────────┘ └─────────────┘ └─────────────┘
        │ 1                             │
        │                               │ 1
        │                               │
┌───────▼────────┐                      │
│ CERTIFICATES   │                      │
├────────────────┤                      │
│ PK id          │                      │
│FK registration │                      │
│    _id         │                      │
│   file_path    │                      │
│  date_issued   │                      │
└────────────────┘                      │
                                        │
                ┌───────────────────────┘
                │
                │
        ┌───────▼──────────────────┐
        │                          │
        │ 1                        │ 1
┌───────▼────────┐        ┌────────▼───────────┐
│     EXAMS      │        │  GENERAL_ADMINS    │
├────────────────┤        ├────────────────────┤
│ PK id          │        │ PK id              │
│    title       │        │ FK user_id         │
│    subject     │        │    full_name       │
│  description   │        │    phone           │
│  total_marks   │        │  organization      │
│ duration_mins  │        │  designation       │
│    date        │        │  created_at        │
│    active      │        │  updated_at        │
│ is_approved    │        └────────────────────┘
│  price_inr     │
│  class_name    │
│FK subject_id   │
│FK school_id    │
│FK created_by   │────────┘
│  _admin_id     │
│  created_at    │
│  updated_at    │
└────────────────┘
        │
        │ 1
        │
        │ M
┌───────▼────────┐
│   QUESTIONS    │
├────────────────┤
│ PK id          │
│ FK exam_id     │
│ question_text  │
│   option_a     │
│   option_b     │
│   option_c     │
│   option_d     │
│ correct_option │
│ question_type  │
│     marks      │
│  created_at    │
│  updated_at    │
└────────────────┘


┌─────────────────┐         ┌──────────────────┐
│   SUBJECTS      │         │  NOTIFICATIONS   │
├─────────────────┤         ├──────────────────┤
│ PK id           │         │ PK id            │
│    name         │         │    message       │
└─────────────────┘         │    role          │
                            │    active        │
┌─────────────────┐         │  created_at      │
│   RESOURCES     │         └──────────────────┘
├─────────────────┤
│ PK id           │
│    title        │
│  description    │
│   price_inr     │
│   image_url     │
│    buy_url      │
│    active       │
│  created_at     │
│  updated_at     │
└─────────────────┘


═══════════════════════════════════════════════════════════════════════

RELATIONSHIPS SUMMARY:
═══════════════════════════════════════════════════════════════════════

1. USER (1) ──── (1) STUDENT
   - One user can have one student profile

2. USER (1) ──── (1) SCHOOL
   - One user can have one school profile

3. USER (1) ──── (1) GENERAL_ADMIN
   - One user can have one general admin profile

4. SCHOOL (1) ──── (M) STUDENTS
   - One school can have many students

5. SCHOOL (1) ──── (M) PAYMENTS
   - One school can have many payments

6. STUDENT (M) ──── (M) EXAMS (via REGISTRATIONS)
   - Many students can register for many exams

7. STUDENT (1) ──── (M) ATTEMPTS
   - One student can attempt many exams

8. STUDENT (1) ──── (M) PAYMENTS
   - One student can make many payments

9. EXAM (1) ──── (M) QUESTIONS
   - One exam can have many questions

10. EXAM (1) ──── (M) REGISTRATIONS
    - One exam can have many registrations

11. EXAM (1) ──── (M) ATTEMPTS
    - One exam can be attempted many times

12. EXAM (1) ──── (M) PAYMENTS
    - One exam can have many payments

13. EXAM (1) ──── (M) RESULTS
    - One exam can have many results

14. EXAM (M) ──── (1) GENERAL_ADMIN
    - Many exams created by one general admin

15. EXAM (M) ──── (1) SUBJECT
    - Many exams belong to one subject

16. REGISTRATION (1) ──── (1) CERTIFICATE
    - One registration can have one certificate

═══════════════════════════════════════════════════════════════════════

KEY ATTRIBUTES:
═══════════════════════════════════════════════════════════════════════

PRIMARY KEYS (PK):
- All tables have an 'id' column as primary key

FOREIGN KEYS (FK):
- user_id: Links to Users table
- student_id: Links to Students table
- school_id: Links to Schools table
- exam_id: Links to Exams table
- subject_id: Links to Subjects table
- created_by_admin_id: Links to General_Admins table
- registration_id: Links to Registrations table

IMPORTANT FIELDS:
- role: superadmin, general_admin, school, student
- status: pending, success, failed (for payments)
- status: In Progress, Completed (for attempts)
- is_approved: Boolean for approval workflow
- active: Boolean for active/inactive status

═══════════════════════════════════════════════════════════════════════
```

## Cardinality Notation:
- **1** = One
- **M** = Many
- **1:1** = One-to-One relationship
- **1:M** = One-to-Many relationship
- **M:M** = Many-to-Many relationship (through junction table)

## Database Tables Count: **15 Tables**

1. users
2. students
3. schools
4. general_admins
5. exams
6. questions
7. registrations
8. attempts
9. payments
10. results
11. certificates
12. subjects
13. resources
14. notifications
15. (migrations - system table)
