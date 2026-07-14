from django.db import models # type: ignore
from django.utils import timezone


# Create your models here.
class teacher_register(models.Model):
    name=models.CharField(max_length=100,null=True,blank=True)
    teacher_id=models.IntegerField(unique=True)
    email_id=models.EmailField(null=True,blank=True)
    phone_number=models.IntegerField(null=True,blank=True)
    password=models.CharField(max_length=100,null=True,blank=True)
    confirm_password=models.CharField(max_length=100,null=True,blank=True)
    
    DEP_CHOICES=[
        ('ComputerScience','ComputerScience'),
        ('Maths','Maths'),
        ('Commerce','Commerce'),
        ('Pyschology','pyschology'),
        ('ELECTRONICS','ELECTRONICS'),
        ('BBA','BBA'),
    ]
    Department=models.CharField(max_length=100,null=True,blank=True,choices=DEP_CHOICES)
    qualification=models.CharField(max_length=100,null=True,blank=True)
    image=models.ImageField(upload_to='image/',null=True,blank=True)
    isapproved = models.BooleanField(default=False)
    isrejected = models.BooleanField(default=False)
    status = models.CharField(
    max_length=20,
    default="pending",
    choices=[("pending","pending"), ("approved","approved"), ("rejected","rejected")]
    )


    def __str__(self):
        return self.name or self.teacher_id

    
class student_register(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)
    student_id = models.IntegerField(unique=True)
    email_id = models.EmailField(null=True, blank=True)
    phone_number = models.IntegerField(null=True, blank=True)
    image = models.FileField(upload_to='image/', null=True, blank=True)
    password = models.CharField(max_length=100, null=True, blank=True)
    confirm_password = models.CharField(max_length=100, null=True, blank=True)

    COURSE_CHOICES = [
        ('BSC IT', 'BSC IT'),
        ('BSC CS', 'BSC CS'),
        ('BCA', 'BCA'),
        ('BSC AI', 'BSC AI'),
        ('BSC MATHS', 'BSC MATHS'),
        ('BSC CHEMISTRY', 'BSC CHEMISTRY'),
        ('BSC PHYSICS', 'BSC PHYSICS'),
        ('BBA', 'BBA'),
        ('BSC PYSCHOLOGY', 'BSC PYSCHOLOGY'),
        ('BSC GEOLOGY', 'BSC GEOLOGY'),
        ('BA GRAPHICS', 'BA GRAPHICS'),
        ('BA MALAYALAM', 'BA MALAYALAM'),
    ]

    course = models.CharField(max_length=100, null=True, blank=True, choices=COURSE_CHOICES)
    embedding = models.JSONField(null=True, blank=True)

    SEM_CHOICES = [
        (1, '1'),
        (2, '2'),
        (3, '3'),
        (4, '4'),
        (5, '5'),
        (6, '6'),
        (7, '7'),
        (8, '8'),
    ]

    semester = models.IntegerField(null=True, blank=True, choices=SEM_CHOICES)
    dateofbirth = models.DateField(null=True, blank=True)
    batch = models.CharField(max_length=100, null=True, blank=True)
    verified = models.BooleanField(default=False)
    is_graduated = models.BooleanField(default=False)

    # ✅ IMPORTANT FIX (does NOT change data)
    # This makes {{ c.user }} show the student name in templates & admin
    def __str__(self):
        return self.name if self.name else f"Student {self.student_id}"


from django.db import models


class  Timetable(models.Model):
    faculty = models.ForeignKey('teacher_register', on_delete=models.CASCADE)
    subject = models.CharField(max_length=100)
    COURSE_CHOICES=[
        ('BSC IT','BSC IT'),
        ('BSC CS','BSC CS'),
        ('BCA','BCA'),
        ('BSC AI','BSC AI'),
        ('BSC MATHS','BSC MATHS'),
        ('BSC CHEMISTRY','BSC CHEMISTRY'),
        ('BSC PHYSICS','BSC PHYSICS'),
        ('BBA','BBA'),
        ('BSC PYSCHOLOGY','BSC PYSCHOLOGY'),
        ('BSC GEOLOGY','BSC GEOLOGY'),
        ('BA GRAPHICS','BA GRAPHICS'),
        ('BA MALAYALAM','BA MALAYALAM'),
    ]
    course= models.CharField(max_length=100,null=True,blank=True,choices=COURSE_CHOICES)
    SEM_CHOICES = [
        (1, '1'),
        (2, '2'),
        (3, '3'),
        (4, '4'),
        (5, '5'),
        (6, '6'),
        (7, '7'),
        (8, '8'),
    ]
    
    semester=models.IntegerField(null=True,blank=True,choices=SEM_CHOICES)
    start_date = models.DateField()
    end_date = models.DateField()

    def __str__(self):
        return f"{self.faculty.name} - {self.subject}"


class TimetableHour(models.Model):
    timetable = models.ForeignKey(Timetable, on_delete=models.CASCADE)
    date = models.DateField()
    hour = models.IntegerField()

    class Meta:
        unique_together = ('timetable', 'date', 'hour')

    def __str__(self):
        return f"{self.date} - Hour {self.hour}"

    

from django.contrib.auth.models import User

class course_material(models.Model):
    teacher = models.ForeignKey(
        teacher_register,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    subject = models.CharField(max_length=100, null=True, blank=True)
    topic = models.CharField(max_length=100, null=True, blank=True)
    description = models.CharField(max_length=100, null=True, blank=True)
    COURSE_CHOICES = [
        ('BSC IT', 'BSC IT'),
        ('BSC CS', 'BSC CS'),
        ('BCA', 'BCA'),
        ('BSC AI', 'BSC AI'),
        ('BSC MATHS', 'BSC MATHS'),
        ('BSC CHEMISTRY', 'BSC CHEMISTRY'),
        ('BSC PHYSICS', 'BSC PHYSICS'),
        ('BBA', 'BBA'),
        ('BSC PYSCHOLOGY', 'BSC PYSCHOLOGY'),
        ('BSC GEOLOGY', 'BSC GEOLOGY'),
        ('BA GRAPHICS', 'BA GRAPHICS'),
        ('BA MALAYALAM', 'BA MALAYALAM'),
    ]

    course = models.CharField(max_length=100, null=True, blank=True, choices=COURSE_CHOICES)

    SEM_CHOICES = [
        (1, '1'),
        (2, '2'),
        (3, '3'),
        (4, '4'),
        (5, '5'),
        (6, '6'),
        (7, '7'),
        (8, '8'),
    ]

    semester = models.IntegerField(null=True, blank=True, choices=SEM_CHOICES)
    document = models.FileField(upload_to='image/', null=True, blank=True)

class student_leave(models.Model):
    student = models.ForeignKey(student_register,on_delete=models.CASCADE,null=True,blank=True)
    teacher = models.ForeignKey(
        teacher_register,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        limit_choices_to={'status': 'approved'}
    )
    LEAVE_TYPE_CHOICES = [
        ('medical', 'Medical Leave'),
        ('personal', 'Personal Leave'),
        ('onduty', 'On Duty Leave'),
        ('emergency', 'Emergency Leave'),
    ]

    leave_type = models.CharField(
        max_length=20,
        choices=LEAVE_TYPE_CHOICES,
        null=True,
        blank=True
    )
    start_date = models.DateField(null=True,blank=True)
    end_date = models.DateField(null=True,blank=True)
    description=models.CharField(max_length=100,null=True,blank=True)
    
    STATUS_CHOICES = [
        ('pending', 'pending'),
        ('approved', 'approved'),
        ('rejected', 'rejected'),
    ]

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default="pending"
    )
class teacher_leave(models.Model):
    teacher = models.ForeignKey(
        teacher_register,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        limit_choices_to={'status': 'approved'}
    )
    LEAVE_TYPE_CHOICES = [
        ('medical', 'Medical Leave'),
        ('personal', 'Personal Leave'),
        ('onduty', 'On Duty Leave'),
        ('emergency', 'Emergency Leave'),
    ]

    leave_type = models.CharField(
        max_length=20,
        choices=LEAVE_TYPE_CHOICES,
        null=True,
        blank=True
    )
    start_date = models.DateField(null=True,blank=True)
    end_date = models.DateField(null=True,blank=True)
    description=models.CharField(max_length=100,null=True,blank=True)
    
    STATUS_CHOICES = [
        ('pending', 'pending'),
        ('approved', 'approved'),
        ('rejected', 'rejected'),
    ]

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default="pending"
    )


class Complaint(models.Model):

    COMPLAINT_CHOICES = [
        ('Misconduct', 'Misconduct'),
        ('Harassment', 'Harassment'),
        ('Unfair Grading', 'Unfair Grading'),
        ('Teaching Quality', 'Teaching Quality'),
        ('Behavior', 'Behavior'),
        ('Other', 'Other'),
    ]

    user = models.ForeignKey(
        student_register,
        on_delete=models.CASCADE
    )

    teacher = models.ForeignKey(
        teacher_register,
        on_delete=models.CASCADE
    )

    complaint_type = models.CharField(
        max_length=50,
        choices=COMPLAINT_CHOICES
    )

    description = models.TextField()

    date = models.DateField(default=timezone.now)

    status = models.CharField(
        max_length=20,
        default='Pending'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    is_seen = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user} - {self.complaint_type}"
class Student_Attendance(models.Model):
    student = models.ForeignKey('student_register', on_delete=models.CASCADE)

    timetable_hour = models.ForeignKey(
        'TimetableHour',
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    date = models.DateField(auto_now_add=True)

    status = models.CharField(
        max_length=10,
        choices=[
            ('Pending','Pending'),
            ('Present', 'Present'),
            ('Absent', 'Absent')
        ],
        default='Pending'
    )
    period= models.IntegerField(null=True,blank=True)

    captured_image = models.ImageField(upload_to='attendance/', null=True, blank=True)

    def __str__(self):
        return f"{self.student.name} - {self.timetable_hour}"

class Assessment(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    link = models.URLField()
    teacher = models.ForeignKey(teacher_register, on_delete=models.CASCADE)
    COURSE_CHOICES=[
        ('BSC IT','BSC IT'),
        ('BSC CS','BSC CS'),
        ('BCA','BCA'),
        ('BSC AI','BSC AI'),
        ('BSC MATHS','BSC MATHS'),
        ('BSC CHEMISTRY','BSC CHEMISTRY'),
        ('BSC PHYSICS','BSC PHYSICS'),
        ('BBA','BBA'),
        ('BSC PYSCHOLOGY','BSC PYSCHOLOGY'),
        ('BSC GEOLOGY','BSC GEOLOGY'),
        ('BA GRAPHICS','BA GRAPHICS'),
        ('BA MALAYALAM','BA MALAYALAM'),
    ]
    course= models.CharField(max_length=100,null=True,blank=True,choices=COURSE_CHOICES)
    SEM_CHOICES=[
        (1, '1'),
        (2, '2'),
        (3, '3'),
        (4, '4'),
        (5, '5'),
        (6, '6'),
        (7, '7'),
        (8, '8'),
        ]
    
    semester=models.IntegerField(null=True,blank=True,choices=SEM_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.title
class AssessmentResult(models.Model):
    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE)
    student = models.ForeignKey(student_register, on_delete=models.CASCADE)
    marks_obtained = models.FloatField()
    out_of_marks = models.FloatField()
    feedback = models.TextField(blank=True, null=True)
    date_recorded = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.name} - {self.assessment.title}"
class Attention(models.Model):
    student = models.ForeignKey(student_register,on_delete=models.CASCADE,null=True,blank=True)
    attention = models.IntegerField(null=True,blank=True)
    created_at = models.DateTimeField(auto_now_add=True,null=True,blank=True)

class LessonPlan(models.Model):
    teacher = models.ForeignKey(teacher_register, on_delete=models.CASCADE)
    note = models.TextField()
    date = models.DateField()
    subject = models.CharField(max_length=100)
    COURSE_CHOICES = [
        ('BSC IT', 'BSC IT'),
        ('BSC CS', 'BSC CS'),
        ('BCA', 'BCA'),
        ('BSC AI', 'BSC AI'),
        ('BSC MATHS', 'BSC MATHS'),
        ('BSC CHEMISTRY', 'BSC CHEMISTRY'),
        ('BSC PHYSICS', 'BSC PHYSICS'),
        ('BBA', 'BBA'),
        ('BSC PYSCHOLOGY', 'BSC PYSCHOLOGY'),
        ('BSC GEOLOGY', 'BSC GEOLOGY'),
        ('BA GRAPHICS', 'BA GRAPHICS'),
        ('BA MALAYALAM', 'BA MALAYALAM'),
    ]

    course = models.CharField(max_length=100, null=True, blank=True, choices=COURSE_CHOICES)
    date_created = models.DateTimeField(auto_now_add=True)

class StudentMarks(models.Model):
    student = models.ForeignKey(student_register, on_delete=models.CASCADE)
    type = models.CharField(max_length=50)  # e.g., 'assignment', 'exam'
    marks_obtained = models.FloatField()
    date_recorded = models.DateTimeField(auto_now_add=True)

class Alerts(models.Model):
    student = models.ForeignKey(student_register, on_delete=models.CASCADE)
    message = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Alert for {self.student.name}: {self.message}"


class Quiz(models.Model):
    title = models.CharField(max_length=255)
    teacher = models.ForeignKey(teacher_register, on_delete=models.CASCADE)
    COURSE_CHOICES = [
        ('BSC IT','BSC IT'), ('BSC CS','BSC CS'), ('BCA','BCA'),
        ('BSC AI','BSC AI'), ('BSC MATHS','BSC MATHS'),
        ('BSC CHEMISTRY','BSC CHEMISTRY'), ('BSC PHYSICS','BSC PHYSICS'),
        ('BBA','BBA'), ('BSC PYSCHOLOGY','BSC PYSCHOLOGY'),
        ('BSC GEOLOGY','BSC GEOLOGY'), ('BA GRAPHICS','BA GRAPHICS'),
        ('BA MALAYALAM','BA MALAYALAM'),
    ]
    SEM_CHOICES = [(i, str(i)) for i in range(1, 9)]
    course = models.CharField(max_length=100, choices=COURSE_CHOICES)
    semester = models.IntegerField(choices=SEM_CHOICES)
    source_filename = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class QuizQuestion(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    option_a = models.CharField(max_length=500)
    option_b = models.CharField(max_length=500)
    option_c = models.CharField(max_length=500)
    option_d = models.CharField(max_length=500)
    correct_answer = models.CharField(max_length=1)  # A, B, C or D

    def __str__(self):
        return f"Q: {self.question_text[:60]}"


class QuizAttempt(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='attempts')
    student = models.ForeignKey(student_register, on_delete=models.CASCADE)
    score = models.IntegerField()
    total_questions = models.IntegerField()
    attempted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('quiz', 'student')

    def __str__(self):
        return f"{self.student.name} - {self.quiz.title} ({self.score}/{self.total_questions})"
    


    
