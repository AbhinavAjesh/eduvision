# EduVision

An AI-powered educational management system built with Django. EduVision integrates face recognition attendance, real-time student attention tracking, AI-generated quizzes, and a full academic management suite for administrators, teachers, and students.

---

## Features

### Admin
- Dashboard with student and teacher counts
- Approve / reject teacher registrations
- Manage students and teachers (view, delete)
- Timetable management (create, edit, delete) — weekdays only (Mon–Fri)
- Leave reports — student and teacher
- Complaint review
- Batch semester promotion (Semester 1–7 → next semester; Semester 8 → Graduated)
- Student marks and assessment result overview

### Teacher
- Profile management
- Timetable and class hour scheduling (Mon–Fri only, conflict detection)
- Course material upload
- Attendance marking (face recognition + manual bulk)
- Student attention capture and behavior analysis
- Leave application and tracking
- Assessment creation and result recording
- Lesson plan management
- Student marks entry
- Alert notifications for their class students
- AI quiz generation from uploaded PDF (powered by Gemini API)
- Publish quizzes to students by course and semester
- View which students attempted each quiz and their scores

### Student
- Profile management
- View timetable and course materials
- View personal attendance percentage with hour-by-hour chart
- Leave application (with edit/delete for pending leaves)
- Submit complaints against teachers
- View assessments and marks
- Take AI-generated quizzes (one attempt per quiz)
- View quiz results and score history
- View alerts

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Django 5.2 (Python 3.10) |
| Database | SQLite (default) |
| Face Recognition | DeepFace (cosine similarity embeddings) |
| Attention Tracking | MediaPipe 0.10.14 Face Mesh + TensorFlow |
| AI Quiz Generation | Google Gemini API (`gemini-2.5-flash`) |
| Computer Vision | OpenCV |
| Image Processing | Pillow |
| Frontend | Vanilla HTML/CSS/JS (no framework) |

---

## Project Structure

```
updated/
├── Eduvision/                  # Django project settings
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── Eduvision_app/              # Main application
│   ├── models.py               # All database models
│   ├── views.py                # All view logic
│   ├── urls.py                 # URL routing
│   ├── utils.py                # FaceAnalyzer (MediaPipe face mesh logic)
│   ├── admin.py
│   ├── migrations/             # Database migrations
│   └── templates/              # HTML templates
├── manage.py
└── requirements.txt
```

---

## Models

| Model | Description |
|---|---|
| `student_register` | Student accounts with course, semester, face embedding, graduation status |
| `teacher_register` | Teacher accounts with department, approval status |
| `Timetable` | Faculty–subject–course–semester schedule |
| `TimetableHour` | Individual class hours per timetable (weekdays only) |
| `course_material` | Uploaded materials per course/semester |
| `student_leave` | Student leave requests |
| `teacher_leave` | Teacher leave requests |
| `Complaint` | Student complaints against teachers |
| `Student_Attendance` | Per-student per-hour attendance records |
| `Assessment` | Assessments created by teachers |
| `AssessmentResult` | Student scores for assessments |
| `Attention` | Attention score snapshots per student |
| `LessonPlan` | Teacher lesson plan notes |
| `StudentMarks` | General marks records |
| `Alerts` | Notification alerts for students |
| `Quiz` | AI-generated quizzes published by teachers |
| `QuizQuestion` | Individual questions (A/B/C/D) belonging to a quiz |
| `QuizAttempt` | Student quiz attempt — score, total, timestamp (one per student per quiz) |

---

## Installation

### Prerequisites
- Python 3.10
- pip
- A webcam (for face recognition and attention tracking features)

### Steps

```bash
# 1. Clone the repository
git clone <repository-url>
cd updated

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Upgrade MediaPipe to fix Windows compatibility
pip install mediapipe==0.10.14

# 5. Apply migrations
python manage.py migrate

# 6. Run the development server
python manage.py runserver
```

The app will be available at `http://127.0.0.1:8000/`.

---

## Default Admin Credentials

The admin account is hardcoded (no database required):

| Field | Value |
|---|---|
| Username | `DIA` |
| Password | `DIA1` |

Log in at `/adminlogin/`.

---

## Environment / API Keys

### Gemini API (Quiz Generation)

Quiz generation uses the Google Gemini API. Set your API key in `settings.py`:

```python
# In settings.py (around line 129)
GEMINI_API_KEY = "your-gemini-api-key"
GEMINI_MODEL = "gemini-2.0-flash"
```

Get a free API key at [aistudio.google.com](https://aistudio.google.com).

---

## User Roles & Login URLs

| Role | Login URL | Registration URL | Password Reset URL |
|---|---|---|---|
| Admin | `/adminlogin/` | Hardcoded credentials | `/forgot-password/admin/` |
| Teacher | `/teacherlogin/` | `/teacherreg/` (requires admin approval) | `/forgot-password/teacher/` |
| Student | `/studentlogin/` | `/studentreg/` (requires admin verification) | `/forgot-password/student/` |

---

## Key Workflows

### Attendance (Face Recognition)
1. Teacher opens `/attendance/` and selects course, semester, and timetable hour.
2. Webcam frames are captured and sent to the server.
3. DeepFace computes face embeddings and matches against stored student embeddings.
4. Matched students are marked Present; unmatched remain Pending.
5. Teacher can manually adjust attendance from the attendance page.

### Attention Tracking
1. After attendance, the capture page (`/capture/`) runs continuously.
2. Each batch of webcam frames is sent to `/analyze_behavior/`.
3. MediaPipe Face Mesh extracts eye, mouth, and head-position landmarks.
4. An attention score (0–100) is computed and saved to the `Attention` model.
5. Alerts are created if attention is very low, eyes are closed too long, or student is looking away.

### AI Quiz Flow (Teacher)
1. Teacher goes to **Quizzes → Generate Quiz** in the sidebar.
2. Uploads a PDF — Gemini extracts text and generates 10 multiple-choice questions.
3. Teacher reviews the questions, fills in **Title, Course, Semester**, and clicks **Publish Quiz**.
4. The quiz is saved to the database and immediately visible to students of that course/semester.
5. Teacher views attempts via **Quizzes → My Quizzes → View Attempts**.

### AI Quiz Flow (Student)
1. Student logs in — the **My Quizzes** sidebar link shows available quizzes.
2. Student clicks **Take Quiz**, answers all questions, and submits.
3. Score is calculated instantly and displayed (colour-coded: green ≥70%, yellow ≥40%, red <40%).
4. Each student can only attempt each quiz once; subsequent visits show **View Result**.

### Batch Promotion
1. Admin navigates to `/batch-promote/`.
2. Selects course and current semester.
3. Previews the list of affected students.
4. Confirms — students in Semesters 1–7 are incremented; Semester 8 students are marked Graduated and deactivated.

### Leave Flow
- Students apply at `/leave_apply/`, view at `/st_leavelist/`, edit/delete pending leaves.
- Teacher reviews student leaves at `/teacher_leave_list/`, approves or rejects.
- Approval/rejection triggers an alert to the student.
- Admin views all leaves at `/adminstdleavelist/` (students) and `/teacher-leave-admin/` (teachers).

### Timetable (Weekday Restriction)
- Timetable hours can only be assigned Monday–Friday.
- Saturday and Sunday dates are excluded from the scheduling UI.
- Any weekend submission is rejected server-side with an error message.

---

## Notes

- Session-based authentication is used throughout (no Django `auth` framework for role logins).
- All attendance percentage calculations exclude `Pending` records — only `Present` and `Absent` count toward totals.
- Graduated students (`is_graduated=True`) are blocked from logging in.
- Teacher accounts require admin approval before login is permitted.
- MediaPipe 0.10.14 is required — versions 0.10.9 and below have a Windows graph-parsing bug that crashes on startup.
>>>>>>> e5c6793 (Initial commit - EduVision AI Educational Suite)
