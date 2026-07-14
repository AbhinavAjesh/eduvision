import os
import warnings
# Suppress MediaPipe/Protobuf warnings at startup
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
warnings.filterwarnings('ignore', category=DeprecationWarning)
warnings.filterwarnings('ignore', message='.*GetPrototype.*')

os.environ["TF_USE_LEGACY_KERAS"] = "1"
from pyexpat.errors import messages
from django.shortcuts import render,HttpResponse,redirect
from django.db.models import Max, Min
from .import models
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from .utils import analyzer
def get_ai():
    import tensorflow
    import base64
    import numpy as np
    import cv2
    import mediapipe as mp
    from deepface import DeepFace
    from io import BytesIO
    from PIL import Image

    return {
        "tf": tensorflow,
        "base64": base64,
        "np": np,
        "cv2": cv2,
        "mp": mp,
        "DeepFace": DeepFace,
        "BytesIO": BytesIO,
        "Image": Image,
    }
def detect(request):
    try:
        ai = get_ai()
    except ImportError:
        return HttpResponse("AI modules are still installing. Please wait.")

    cv2 = ai["cv2"]
    DeepFace = ai["DeepFace"]
    np = ai["np"]

    # now safe to use
import tensorflow
import base64
import numpy as np
import cv2
import mediapipe as mp
from deepface import DeepFace
from io import BytesIO
from PIL import Image

# Create your views here.
def index(request):
    return render(request,'index.html')

def teacherreg(request):
    if request.method=='POST':
        name=request.POST.get('name')
        teacher_id=request.POST.get('teacher_id')
        email_id=request.POST.get('email_id')
        phone_number=request.POST.get('phone_number')
        qualification=request.POST.get('qualification')
        department=request.POST.get('department')
        password=request.POST.get('password')
        confirm_password=request.POST.get('confirm_password')
        image=request.FILES.get('image')

        if not teacher_id or not str(teacher_id).strip().isdigit():
            return HttpResponse('<script>alert("Teacher ID must be a number"); window.location.href="/teacherreg/";</script>')

        if password==confirm_password:
            if models.teacher_register.objects.filter(teacher_id=teacher_id).exists():
                return HttpResponse('already exists')
            else:
                teacher=models.teacher_register(name=name,teacher_id=teacher_id,email_id=email_id,phone_number=phone_number,qualification=qualification, Department=department,password=password,confirm_password=confirm_password,image=image)
                teacher.save()
                return redirect('index')
        return HttpResponse('<script>alert("passwords do not match"); window.location.href="/teacherreg/";</script>')
    else:
        return render(request,'teacherreg.html')   
    


def teacherlogin(request):
    if request.method == 'POST':
        teacher_id = request.POST.get('teacher_id')
        password = request.POST.get('password')

        try:
            user = models.teacher_register.objects.get(teacher_id=teacher_id)

            if user.password == password:

                # Check approval status
                if user.status == "approved":
                    request.session['teacher_id'] = teacher_id
                    return redirect('teacherhome')

                elif user.status == "rejected":
                    return HttpResponse("Your account has been rejected. Contact admin.")

                else:  # pending
                    return HttpResponse("Your account is pending admin approval. You cannot log in yet.")

            else:
                return HttpResponse("Incorrect password")

        except models.teacher_register.DoesNotExist:
            return HttpResponse("Teacher not found")

    return render(request, 'teacherlogin.html')


def forgot_password(request, user_type):
    role_config = {
        'teacher': {
            'model': models.teacher_register,
            'lookup_field': 'teacher_id',
            'lookup_label': 'Teacher ID',
            'login_url': 'teacherlogin',
            'title': 'Teacher Password Reset',
        },
        'student': {
            'model': models.student_register,
            'lookup_field': 'student_id',
            'lookup_label': 'Student ID',
            'login_url': 'studentlogin',
            'title': 'Student Password Reset',
        },
    }

    if user_type == 'admin':
        return render(request, 'forgot_password.html', {
            'user_type': user_type,
            'title': 'Admin Password Reset',
            'login_url': 'adminlogin',
            'lookup_field': 'username',
            'lookup_label': 'Admin Username',
            'self_service_available': False,
            'info': 'Admin login still uses a fixed hardcoded credential in the codebase, so self-service reset is not available here yet.',
        })

    config = role_config.get(user_type)
    if not config:
        return redirect('index')

    context = {
        'user_type': user_type,
        'title': config['title'],
        'login_url': config['login_url'],
        'lookup_field': config['lookup_field'],
        'lookup_label': config['lookup_label'],
        'self_service_available': True,
    }

    if request.method == 'POST':
        identifier = request.POST.get(config['lookup_field'], '').strip()
        email = request.POST.get('email_id', '').strip()
        new_password = request.POST.get('new_password', '')
        confirm_password = request.POST.get('confirm_password', '')

        context['entered_identifier'] = identifier
        context['entered_email'] = email

        if not identifier or not email or not new_password or not confirm_password:
            context['error'] = 'All fields are required.'
            return render(request, 'forgot_password.html', context)

        if new_password != confirm_password:
            context['error'] = 'Passwords do not match.'
            return render(request, 'forgot_password.html', context)

        lookup_kwargs = {
            config['lookup_field']: identifier,
            'email_id__iexact': email,
        }
        user = config['model'].objects.filter(**lookup_kwargs).first()

        if not user:
            context['error'] = f'No {user_type} account matched that ID and email.'
            return render(request, 'forgot_password.html', context)

        user.password = new_password
        if hasattr(user, 'confirm_password'):
            user.confirm_password = confirm_password
        user.save()

        context['success'] = 'Password updated successfully. You can log in now.'

    return render(request, 'forgot_password.html', context)

    
from datetime import date
def teacherhome(request):
    if 'teacher_id' not in request.session:
        return redirect('teacherlogin')

    teacher_id = request.session.get('teacher_id')
    today = date.today()

    try:
        teacher = models.teacher_register.objects.get(teacher_id=teacher_id)
    except models.teacher_register.DoesNotExist:
        return redirect('teacherlogin')
    
    lessonplan = models.LessonPlan.objects.filter(teacher=teacher).order_by('-date_created')[:5]
    
    # Get all alerts from database
    alerts = models.Alerts.objects.all().order_by('-created_at')[:5]
    
    # Today's timetable slots (weekdays only)
    if today.weekday() < 5:
        timetable = TimetableHour.objects.filter(
            timetable__faculty__teacher_id=teacher.teacher_id,
            date=today
        ).select_related('timetable').order_by('hour')
    else:
        timetable = TimetableHour.objects.none()

    # Get unique course/semester combinations the teacher has today
    courses_semesters = timetable.values(
        'timetable__course', 'timetable__semester'
    ).distinct()

    # Fetch all students from those course/semester pairs
    students = student_register.objects.none()
    for cs in courses_semesters:
        course = cs['timetable__course']
        semester = cs['timetable__semester']
        if course and semester:
            students |= student_register.objects.filter(
                course=course,
                semester=semester
            ).annotate(
                total_days=Count('student_attendance', filter=Q(student_attendance__status__in=['Present','Absent'])),
                present_days=Count('student_attendance', filter=Q(student_attendance__status='Present')),
                attendance_percent=ExpressionWrapper(
                    Case(
                        When(total_days=0, then=Value(0.0)),
                        default=ExpressionWrapper(
                            F('present_days') * 100.0 / F('total_days'),
                            output_field=FloatField()
                        )
                    ),
                    output_field=FloatField()
                )
            )

    context = {
        'teacher': teacher,
        'timetable': timetable,
        'students': students.order_by('name'),  # or 'student_id'
        'lessonplans': lessonplan,
        'alerts': alerts,
    }

    return render(request, 'teacherhome.html', context)

def teacher_profile(request):
    if 'teacher_id' in request.session:
        teacher_id=request.session['teacher_id']
        try:
            teacher=models.teacher_register.objects.get(teacher_id=teacher_id)
            return render(request,'teacher_profile.html',{'teacher':teacher})
        except models.teacher_register.DoesNotExist:
            return HttpResponse('teacher not found')
    return HttpResponse('Page not found')
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from .models import TimetableHour, student_register, Student_Attendance
from datetime import date

def mark_attendance_manual(request, timetable_hour_id):
    """
    Shows list of students for a specific timetable slot (class)
    and allows marking Present/Absent manually.
    """
    if 'teacher_id' not in request.session:
        return redirect('teacherlogin')

    timetable_hour = get_object_or_404(
        TimetableHour,
        id=timetable_hour_id,
        timetable__faculty__teacher_id=request.session['teacher_id']
    )

    today = date.today()

    # Get students enrolled in this course/semester
    students = student_register.objects.filter(
        course=timetable_hour.timetable.course,
        semester=timetable_hour.timetable.semester
    ).order_by('name')

    # Get current attendance records for today for this slot
    existing_attendance = {
        att.student_id: att.status
        for att in Student_Attendance.objects.filter(
            timetable_hour=timetable_hour,
            date=today
        )
    }

    if request.method == "POST":
        student_ids = request.POST.getlist('student_ids')  # multiple select
        action = request.POST.get('action')  # 'present' or 'absent'

        if not student_ids:
            messages.warning(request, "No students selected.")
        else:
            for sid in student_ids:
                student = student_register.objects.filter(id=sid).first()
                if student:
                    att, created = Student_Attendance.objects.get_or_create(
                        student=student,
                        timetable_hour=timetable_hour,
                        date=today,
                        defaults={
                            'status': 'Pending',
                            # captured_image left blank for manual entry
                        }
                    )
                    att.status = 'Present' if action == 'present' else 'Absent'
                    att.save()

            messages.success(request, f"{len(student_ids)} students marked as {action.capitalize()}.")
        return redirect('mark_attendance_manual', timetable_hour_id=timetable_hour_id)

    context = {
        'timetable_hour': timetable_hour,
        'students': students,
        'existing_attendance': existing_attendance,
        'today': today,
        'teacher': request.session.get('teacher_id'),  # optional
    }

    return render(request, 'mark_attendance_manual.html', context)


def mark_attendance_bulk(request):
    """
    Optional: AJAX endpoint for quick bulk marking (if you want checkboxes + one button)
    """
    if request.method == "POST" and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        timetable_hour_id = request.POST.get('timetable_hour_id')
        student_ids = request.POST.getlist('student_ids[]')
        status = request.POST.get('status')

        if not timetable_hour_id or not student_ids or status not in ['Present', 'Absent']:
            return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)

        try:
            th = TimetableHour.objects.get(id=timetable_hour_id)
            today = date.today()

            for sid in student_ids:
                student = student_register.objects.get(id=sid)
                att, _ = Student_Attendance.objects.get_or_create(
                    student=student,
                    timetable_hour=th,
                    date=today,
                    defaults={'status': 'Pending'}
                )
                att.status = status
                att.save()

            return JsonResponse({
                'success': True,
                'message': f"{len(student_ids)} students marked as {status}"
            })
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)

    return JsonResponse({'success': False, 'message': 'Method not allowed'}, status=405)
from django.shortcuts import render, redirect
from django.http import HttpResponse
from . import models

def teacher_editprofile(request):
    if 'teacher_id' not in request.session:
        return redirect('teacherlogin')

    teacher_id = request.session['teacher_id']

    try:
        teacher = models.teacher_register.objects.get(teacher_id=teacher_id)

        if request.method == 'POST':
            teacher.name = request.POST.get('name')
            teacher.teacher_id = request.POST.get('teacher_id')
            teacher.email_id = request.POST.get('email_id')
            teacher.phone_number = request.POST.get('phone_number')
            teacher.qualification = request.POST.get('qualification')
            teacher.Department = request.POST.get('department')
            teacher.password = request.POST.get('password')
            teacher.confirm_password = request.POST.get('confirm_password')

            if request.FILES.get('image'):
                teacher.image = request.FILES.get('image')

            teacher.save()

            # update session if teacher_id changed
            request.session['teacher_id'] = teacher.teacher_id

            return redirect('teacher_profile')

        return render(request, 'teacheredit.html', {'teacher': teacher})

    except models.teacher_register.DoesNotExist:
        return HttpResponse('Teacher not found!')
    
def logout(request):
    request.session.flush()
    return redirect('index')


    
    
            




def _generate_embedding_background(user_pk, img_path):
    import threading
    def run():
        try:
            vector = get_embedding(img_path)
            student = models.student_register.objects.get(pk=user_pk)
            student.embedding = vector.tolist()
            student.save()
            print(f"[EMBED] Embedding saved for student pk={user_pk}")
        except Exception as e:
            print(f"[EMBED WARNING] Failed for student pk={user_pk}: {e}")
    t = threading.Thread(target=run, daemon=True)
    t.start()

def studentreg(request):
    if request.method=='POST':
        name=request.POST.get('name')
        student_id=request.POST.get('student_id')
        phone_number=request.POST.get('phone_number')
        email_id=request.POST.get('email_id')
        semester=request.POST.get('semester')
        password=request.POST.get('password')
        confirm_password=request.POST.get('confirm_password')
        image=request.FILES.get('image')
        dateofbirth=request.POST.get('dateofbirth')
        course=request.POST.get('course')
        batch=request.POST.get('batch')

        if not student_id or not str(student_id).strip().isdigit():
            return HttpResponse('<script>alert("Student ID must be a number"); window.location.href="/studentreg/";</script>')

        if not image:
            return HttpResponse('<script>alert("Please upload a registration image"); window.location.href="/studentreg/";</script>')

        print(semester)
        if password==confirm_password:
            if models.student_register.objects.filter(student_id=student_id).exists():
                return HttpResponse('already exists')
            else:
                user=models.student_register(name=name,student_id=student_id,phone_number=phone_number,
                                             email_id=email_id,semester=semester,password=password,confirm_password=confirm_password,
                                             image=image,dateofbirth=dateofbirth,course=course,batch=batch,verified=True)
                user.save()
                # Generate face embedding in background so page redirects immediately
                _generate_embedding_background(user.pk, user.image.path)
                return redirect('index')
        return HttpResponse('<script>alert("passwords do not match"); window.location.href="/studentreg/";</script>')
    else:
        return render(request,'studentreg.html')
    
def studentlogin(request):
    if request.method=='POST':
        student_id=request.POST.get('student_id')
        password=request.POST.get('password')
        try:
            user=models.student_register.objects.get(student_id=student_id)
            if user.password==password:
                if user.is_graduated:
                    return HttpResponse('Your account has been marked as graduated and is no longer active.')
                request.session['student_id']=student_id
                return redirect('studenthome')
            else:
                return HttpResponse('Incorrect password')
        except models.student_register.DoesNotExist:
            return HttpResponse('Student not found')
    else:
        return render(request,'studentlogin.html')
    


from django.shortcuts import render, redirect
from django.db.models import Count, Q, FloatField, ExpressionWrapper, Case, When, F
from .models import student_register, Student_Attendance  # add your other models if needed

from django.shortcuts import render, redirect
from django.db.models import Count, Q, FloatField, ExpressionWrapper, Case, When, F
from .models import student_register, Student_Attendance

def studenthome(request):
    if not request.session.get('student_id'):
        return redirect('studentlogin')

    try:
        student = student_register.objects.get(student_id=request.session['student_id'])
    except student_register.DoesNotExist:
        return redirect('studentlogin')

    # ─── Overall attendance % ───────────────────────────────────────────────
    attendance_stats = Student_Attendance.objects.filter(student=student).aggregate(
        total=Count('id', filter=Q(status__in=['Present', 'Absent'])),
        present=Count('id', filter=Q(status='Present')),
    )

    total_days = attendance_stats['total'] or 0
    present_days = attendance_stats['present'] or 0

    attendance_percent = round((present_days / total_days * 100), 1) if total_days > 0 else 0.0

    # ─── Attendance grouped by hour slot ────────────────────────────────────
    hour_attendance = (
        Student_Attendance.objects
        .filter(student=student)
        .values('timetable_hour__hour')
        .annotate(
            total=Count('id'),
            present=Count('id', filter=Q(status='Present')),
        )
        .order_by('timetable_hour__hour')
    )

    # Prepare Chart.js data - now two lines: total vs attended
    chart_labels = []
    chart_total = []     # total classes per hour
    chart_attended = []  # present per hour

    for item in hour_attendance:
        hour_value = item['timetable_hour__hour']
        label = f"Hour {hour_value}" if hour_value is not None else "Unknown"
        chart_labels.append(label)
        chart_total.append(item['total'])
        chart_attended.append(item['present'])

    # Fallback if no data
    if not chart_labels:
        chart_labels = ["No attendance records yet"]
        chart_total = [0]
        chart_attended = [0]

    context = {
        'student': student,
        'attendance_percent': attendance_percent,
        'present_days': present_days,
        'total_days': total_days,
        'attendance_status_class': 'up' if attendance_percent >= 75 else 'down',
        'chart_labels_json': chart_labels,
        'chart_total_json': chart_total,
        'chart_attended_json': chart_attended,
    }

    return render(request, 'studenthome.html', context)
def profile(request):
    if 'student_id' in request.session:
        student_id=request.session['student_id']
        try:
            student=models.student_register.objects.get(student_id=student_id)
            return render(request,'profile.html',{'student':student})
        except models.student_register.DoesNotExist:
            return HttpResponse('Student not found')
    return HttpResponse('Page not found')

from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import student_register


def edituser_profile(request):
    if 'student_id' not in request.session:
        return redirect('studentlogin')

    sid = request.session['student_id']

    try:
        student = student_register.objects.get(student_id=sid)
    except student_register.DoesNotExist:
        return HttpResponse("Student not found")

    if request.method == "POST":
        student.name = request.POST.get('name')
        student.email_id = request.POST.get('email_id')
        student.phone_number = request.POST.get('phone_number')
        student.course = request.POST.get('course')
        student.semester = request.POST.get('semester')
        student.dateofbirth = request.POST.get('dateofbirth')
        student.batch = request.POST.get('batch')

        # update password only if entered
        if request.POST.get('password'):
            student.password = request.POST.get('password')
            student.confirm_password = request.POST.get('confirm_password')

        # update image only if uploaded
        if request.FILES.get('image'):
            student.image = request.FILES['image']

        student.save()
        return redirect('profile')

    return render(request, 'edituser_profile.html', {'student': student})



    
def adminlogin(request):
    if request.method =='POST':
        username=request.POST.get('username')
        password=request.POST.get('password')
        adminusername="DIA"
        adminpassword="DIA1"
        try:
            if adminusername==username:
                if adminpassword==password:
                    request.session['adminusername']=adminusername
                    return redirect('adminhome')
                else:
                    return HttpResponse("Invalid password")
            else:
                return HttpResponse("Invalid usrname")
            
        except:
            return HttpResponse("ADMIN DOES NOT EXIST")
        
    else:
        return render(request,'adminlogin.html')
    
    
    
def adminhome(request):
        if 'adminusername' not in request.session:
            return redirect('adminlogin')
        return render(request,'adminhome.html', {
            'student_count': student_register.objects.count(),
            'teacher_count': teacher_register.objects.count(),
        })

from django.shortcuts import render
from django.db.models import Count, Q,Case, When, Value, FloatField, ExpressionWrapper, F
from .models import student_register, Student_Attendance
from django.db.models import Count, Q, F, FloatField, ExpressionWrapper, Case, When, Value

def userlist(request):
    users = student_register.objects.all().annotate(
        total_days=Count('student_attendance', filter=Q(student_attendance__status__in=['Present','Absent'])),
        present_days=Count(
            'student_attendance',
            filter=Q(student_attendance__status='Present')
        ),
        attendance_percent=ExpressionWrapper(
            Case(
                When(total_days=0, then=Value(0.0)),
                default=ExpressionWrapper(
                    F('present_days') * 100.0 / F('total_days'),
                    output_field=FloatField()
                )
            ),
            output_field=FloatField()
        )
    ).order_by('course', 'semester', 'name', 'student_id')

    return render(request, 'userlist.html', {'users': users})

def get_students(request):
    course = request.GET.get("course")
    semester = request.GET.get("semester")
    print(course,semester)
    students = student_register.objects.filter(
        course=course,
        semester=semester,
        # verified=True
    )
    print(students)
    return JsonResponse({
        "students":[
            {"id":s.id,"name":s.name,"student_id":s.student_id}
            for s in students
        ]
    })


from django.shortcuts import get_object_or_404, redirect
from . import models

from django.shortcuts import get_object_or_404, redirect
from . import models

def delete_user(request, id):
    user = get_object_or_404(models.student_register, id=id)
    user.delete()
    return redirect('userlist')

def teacherlist(request):
    teacher=models.teacher_register.objects.all()
    return render(request,'teacherlist.html',{'teacher':teacher})

def delete_teacher(request,id):
    teacher=models.teacher_register.objects.get(id=id)
    teacher.delete()
    return redirect('teacherlist')

def approveteacher(request, id):
    teacher = models.teacher_register.objects.get(id=id)
    teacher.isapproved = True
    teacher.isrejected = False
    teacher.status = "approved"
    teacher.save()
    return redirect('teacherlist')


def rejectteacher(request, id):
    teacher = models.teacher_register.objects.get(id=id)
    teacher.isapproved = False
    teacher.isrejected = True
    teacher.status = "rejected"
    teacher.save()
    return redirect('teacherlist')


from datetime import datetime, timedelta
from django.shortcuts import render, redirect
from .models import teacher_register, Timetable, TimetableHour, student_register


# -----------------------------
# Teacher Timetable Management
# -----------------------------

def add_timetable(request, teacher_id):
    teacher = teacher_register.objects.filter(id=teacher_id).first()
    if not teacher:
        return redirect('timetablelist')

    if request.method == "POST":
        timetable = Timetable.objects.create(
            faculty=teacher,
            subject=request.POST.get('subject'),
            course=request.POST.get('course'),
            semester=request.POST.get('semester'),
            start_date=request.POST.get('start_date'),
            end_date=request.POST.get('end_date')
        )
        return redirect('add_hours', timetable.id)

    return render(request, 'add_timetable.html', {'teacher': teacher})


def edit_timetable(request, timetable_id):
    timetable = Timetable.objects.filter(id=timetable_id).first()
    if not timetable:
        return redirect('timetablelist')

    if request.method == "POST":
        timetable.subject = request.POST.get('subject')
        timetable.course = request.POST.get('course')
        timetable.semester = request.POST.get('semester')
        timetable.start_date = request.POST.get('start_date')
        timetable.end_date = request.POST.get('end_date')
        timetable.save()
        return redirect('update_hours', timetable.id)

    return render(request, 'edit_timetable.html', {'timetable': timetable})


def delete_timetable(request, timetable_id):
    timetable = Timetable.objects.filter(id=timetable_id).first()
    if timetable:
        timetable.delete()
    return redirect('timetablelist')


def timetablelist(request):
    timetables = Timetable.objects.all().select_related('faculty')
    return render(request, 'timetablelist.html', {'timetables': timetables})

#
# def teachertimetable(request, teacher_id):
#     teacher = teacher_register.objects.filter(id=teacher_id).first()
#     if not teacher:
#         return render(request, 'teachertimetable.html', {
#             'teacher': None,
#             'hours': [],
#         })
#
#     hours = TimetableHour.objects.filter(
#         timetable__faculty=teacher
#     ).select_related('timetable').order_by('date', 'hour')
#
#     days = [
#         (0, 'Mon'),
#         (1, 'Tue'),
#         (2, 'Wed'),
#         (3, 'Thu'),
#         (4, 'Fri'),
#         (5, 'Sat'),
#         (6, 'Sun'),
#     ]
#
#     hour_slots = [1, 2, 3, 4, 5, 6]
#
#     return render(request, 'teachertimetable.html', {
#         'teacher': teacher,
#         'hours': hours,
#         'days': days,
#         'hour_slots': hour_slots,
#     })
#

from datetime import timedelta
from django.shortcuts import render, redirect
from .models import Timetable, TimetableHour


def update_hours(request, timetable_id):

    timetable = Timetable.objects.filter(id=timetable_id).select_related('faculty').first()
    if not timetable:
        return redirect('timetablelist')

    teacher = timetable.faculty

    hours = [
        (1, "Hour 1"),
        (2, "Hour 2"),
        (3, "Hour 3"),
        (4, "Hour 4"),
        (5, "Hour 5"),
        (6, "Hour 6"),
    ]

    start = timetable.start_date
    end = timetable.end_date

    dates = []
    current = start
    while current <= end:
        dates.append(current)
        current += timedelta(days=1)

    # existing timetable hours
    existing = TimetableHour.objects.filter(timetable=timetable)

    existing_set = set(
        f"{e.date.strftime('%Y-%m-%d')}|{e.hour}"
        for e in existing
    )

    # hours used by same teacher in other timetables
    teacher_existing = TimetableHour.objects.filter(
        timetable__faculty=teacher
    ).exclude(timetable=timetable)

    teacher_existing_set = set(
        f"{e.date.strftime('%Y-%m-%d')}|{e.hour}"
        for e in teacher_existing
    )

    # hours already used by the same class (course + semester) in other timetables
    class_existing = TimetableHour.objects.filter(
        timetable__course=timetable.course,
        timetable__semester=timetable.semester
    ).exclude(timetable=timetable)

    class_existing_set = set(
        f"{e.date.strftime('%Y-%m-%d')}|{e.hour}"
        for e in class_existing
    )

    if request.method == "POST":

        selected = request.POST.getlist("schedule")

        # delete old hours
        TimetableHour.objects.filter(timetable=timetable).delete()

        for item in selected:
            date_part, hour_part = item.split("|")

            TimetableHour.objects.create(
                timetable=timetable,
                date=date_part,
                hour=hour_part
            )

        return redirect("timetablelist")

    return render(request, "update_hours.html", {
        "timetable": timetable,
        "teacher": teacher,
        "hours": hours,
        "dates": dates,
        "existing_set": existing_set,
        "teacher_existing_set": teacher_existing_set,
        "class_existing_set": class_existing_set,
    })

def teachertimetable(request, teacher_id):
    teacher = teacher_register.objects.filter(id=teacher_id).first()
    if not teacher:
        return render(request, 'teachertimetable.html', {
            'teacher': None,
            'hours': [],
            'students': [],
        })

    # Get timetable hours
    hours = TimetableHour.objects.filter(
        timetable__faculty=teacher
    ).select_related('timetable').order_by('date', 'hour')

    # Get distinct course & semester taught by this teacher
    timetables = Timetable.objects.filter(faculty=teacher)

    students = student_register.objects.none()

    if timetables.exists():
        q = Q()
        for tt in timetables:
            q |= Q(course=tt.course, semester=tt.semester)
        students = student_register.objects.filter(q, verified=True)


    days = [
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
    ]

    hour_slots = [1, 2, 3, 4, 5, 6]

    return render(request, 'teachertimetable.html', {
        'teacher': teacher,
        'hours': hours,
        'days': days,
        'hour_slots': hour_slots,
        'students': students,
    })

# -----------------------------
# Timetable Hours Management
# -----------------------------
from datetime import datetime, timedelta
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Timetable, TimetableHour


def add_hours(request, timetable_id):
    timetable = Timetable.objects.filter(id=timetable_id).first()
    if not timetable:
        return redirect('timetablelist')

    teacher = timetable.faculty

    # Build all dates — weekdays only
    dates = []
    current = timetable.start_date
    while current <= timetable.end_date:
        if current.weekday() < 5:  # 0=Mon … 4=Fri
            dates.append(current)
        current += timedelta(days=1)

    # Hour slots
    hours = [
        (1, "9:00 - 10:00"),
        (2, "10:00 - 11:00"),
        (3, "11:00 - 12:00"),
        (4, "12:00 - 1:00"),
        (5, "2:00 - 3:00"),
        (6, "3:00 - 4:00"),
    ]

    # -------------------------
    # EXISTING (same timetable)
    # -------------------------
    existing = TimetableHour.objects.filter(timetable=timetable)

    existing_set = set(
        f"{e.date.strftime('%Y-%m-%d')}|{e.hour}"
        for e in existing
    )

    # -------------------------
    # TEACHER BUSY SLOTS
    # -------------------------
    teacher_existing = TimetableHour.objects.filter(
        timetable__faculty=teacher
    ).exclude(timetable=timetable)

    teacher_existing_set = set(
        f"{e.date.strftime('%Y-%m-%d')}|{e.hour}"
        for e in teacher_existing
    )

    # -------------------------
    # CLASS BUSY SLOTS
    # -------------------------
    class_existing = TimetableHour.objects.filter(
        timetable__course=timetable.course,
        timetable__semester=timetable.semester
    ).exclude(timetable=timetable)

    class_existing_set = set(
        f"{e.date.strftime('%Y-%m-%d')}|{e.hour}"
        for e in class_existing
    )

    # -------------------------
    # SAVE LOGIC
    # -------------------------
    if request.method == "POST":
        selected = request.POST.getlist("schedule")

        for item in selected:
            if '|' not in item:
                continue

            d, h = item.split('|')
            date_obj = datetime.strptime(d, "%Y-%m-%d").date()
            hour_int = int(h)

            # 🔒 WEEKEND BLOCK
            if date_obj.weekday() >= 5:
                messages.error(request, f"Cannot assign timetable on weekends ({date_obj.strftime('%A, %d %b %Y')})")
                continue

            # 🔒 TEACHER CONFLICT
            teacher_conflict = TimetableHour.objects.filter(
                timetable__faculty=teacher,
                date=date_obj,
                hour=hour_int
            ).exclude(timetable=timetable).first()

            # 🔒 CLASS CONFLICT
            class_conflict = TimetableHour.objects.filter(
                timetable__course=timetable.course,
                timetable__semester=timetable.semester,
                date=date_obj,
                hour=hour_int
            ).exclude(timetable=timetable).first()

            if teacher_conflict:
                messages.error(
                    request,
                    f"Teacher already has class at {date_obj} (Hour {hour_int})"
                )
                continue

            elif class_conflict:
                messages.error(
                    request,
                    f"This class already has another teacher at {date_obj} (Hour {hour_int})"
                )
                continue

            else:
                TimetableHour.objects.create(
                    timetable=timetable,
                    date=date_obj,
                    hour=hour_int
                )

        return redirect('timetablelist')

    # -------------------------
    # RENDER
    # -------------------------
    return render(request, 'add_hours.html', {
        'timetable': timetable,
        'teacher': teacher,
        'dates': dates,
        'hours': hours,
        'existing_set': existing_set,
        'teacher_existing_set': teacher_existing_set,
        'class_existing_set': class_existing_set,  # ✅ IMPORTANT
    })
 
# -----------------------------
# Student Timetable View
# -----------------------------
from django.shortcuts import render, redirect
from datetime import timedelta
from django.utils import timezone
from .models import student_register, TimetableHour, Student_Attendance
# -----------------------------
# Student Timetable View
# -----------------------------
from django.shortcuts import render, redirect
from datetime import timedelta
from django.utils import timezone
from .models import student_register, TimetableHour, Student_Attendance


def student_timetable_view(request):
    student_id = request.session.get('student_id')
    if not student_id:
        return redirect('studentlogin')   # ← use your real login url name

    try:
        student = student_register.objects.get(student_id=student_id)
    except student_register.DoesNotExist:
        return redirect('studentlogin')

    # Get all timetable slots for this student's course + semester
    timetable_hours = TimetableHour.objects.filter(
        timetable__course=student.course,
        timetable__semester=student.semester,
    ).select_related(
        'timetable',
        'timetable__faculty'
    ).order_by('date', 'hour')

    # ─── Prepare data for grid display ───────────────────────────────────────
    # Typical college hours (adjust according to your system)
    hour_slots = range(1, 8)   # Hour 1 to Hour 8 – change as needed

    # Days: Monday=0 ... Sunday=6
    days = [
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    ]

    # Enrich each timetable hour with the student's attendance status
    enriched_slots = []
    for slot in timetable_hours:
        attendance = Student_Attendance.objects.filter(
            student=student,
            timetable_hour=slot,
            date=slot.date
        ).first()

        status = attendance.status if attendance else 'Not Marked'
        status_class = {
            'Present': 'present',
            'Absent': 'absent',
            'Pending': 'pending',
        }.get(status, 'not-marked')

        enriched_slots.append({
            'slot': slot,
            'status': status,
            'status_class': status_class,
        })

    context = {
        'student': student,
        'timetable_hours': enriched_slots,   # now contains status
        'hour_slots': hour_slots,
        'days': days,
    }

    return render(request, 'st_view_timetable.html', context)


# def timetable_view(request):
#     teacher_id = request.session.get('teacher_id')
#     if not teacher_id:
#         return redirect('teacher_login')

#     teacher = teacher_register.objects.filter(teacher_id=teacher_id).first()
#     if not teacher:
#         return redirect('teacher_login')

#     timetables = Timetable.objects.filter(faculty=teacher)

#     return render(request, 'timetable_view.html', {
#         'teacher': teacher,
#         'timetables': timetables
#     })


# def daily_timetable(request):
#     today = timezone.now().date()

#     # get logged-in teacher
#     teacher = teacher_register.objects.get(user=request.user)

#     # filter timetable for today
#     timetable = Timetable.objects.filter(
#         faculty=teacher,
#         date=today
#     ).order_by('hour')

#     return render(request, 'daily_timetable.html', {
#         'timetable': timetable,
#         'today': today
#     })








from django.shortcuts import render, redirect
from . import models

def upload_files(request):

    if 'teacher_id' not in request.session:
        return redirect('teacherlogin')

    teacher_obj = models.teacher_register.objects.get(
        teacher_id=request.session['teacher_id']
    )

    if request.method == 'POST':
        subject = request.POST.get('subject')
        description = request.POST.get('description')
        semester = request.POST.get('semester')
        course = request.POST.get('course')
        topic = request.POST.get('topic')
        document = request.FILES.get('document')

        models.course_material.objects.create(
            teacher=teacher_obj,
            subject=subject,
            description=description,
            topic=topic,
            document=document,
            course=course,
            semester=semester
        )

        return redirect('teacherhome')

    return render(request, 'upload_files.html')

from django.contrib.auth.decorators import login_required

def my_materials(request):

    if 'teacher_id' not in request.session:
        return redirect('teacherlogin')

    teacher_obj = models.teacher_register.objects.get(
        teacher_id=request.session['teacher_id']
    )

    materials = models.course_material.objects.filter(
        teacher=teacher_obj
    )

    return render(request, 'my_materials.html', {
        'materials': materials
    })


def materiallist(request):
    material=models.course_material.objects.all()
    return render(request,'view_material.html',{'material':material})

def materiallistTeacher(request):
    print("Teacher ID:", request.session.get('teacher_id'))
    teacher = get_object_or_404(teacher_register, teacher_id=request.session.get('teacher_id'))
    material=models.course_material.objects.filter(teacher=teacher)
    return render(request,'view_material.html',{'material':material})

def materiallistStudent(request):
    if 'student_id' not in request.session:
        return redirect('studentlogin')
    student = get_object_or_404(models.student_register, student_id=request.session['student_id'])
    material = models.course_material.objects.filter(course=student.course, semester=student.semester)
    return render(request, 'view_material.html', {'material': material})



from django.shortcuts import render, redirect
from . import models  # assuming your models are in the same app

def apply_leave(request):
    # check if student is logged in
    if 'student_id' not in request.session:
        return redirect('studentlogin')  # redirect if not logged in

    session_student_id = request.session['student_id']

    # fetch student safely
    try:
        student = models.student_register.objects.get(student_id=session_student_id)
    except models.student_register.DoesNotExist:
        # if session has invalid student_id, redirect to login
        return redirect('studentlogin')

    # fetch only approved teachers
    teachers = models.teacher_register.objects.filter(status="approved")

    if request.method == "POST":
        models.student_leave.objects.create(
            student=student,
            teacher_id=request.POST.get("teacher"),
            leave_type=request.POST.get("leave_type"),
            start_date=request.POST.get("start_date"),
            end_date=request.POST.get("end_date"),
            description=request.POST.get("description")
        )
        #return redirect('teacher_leave_list')
        return redirect('st_leavelist') # redirect to student's leave list after applying

    return render(request, 'leave_apply.html', {
        'teachers': teachers,
        'student': student  # send student to template for auto-display
    })

def leavelist(request):
    if 'student_id' not in request.session:
        return redirect('studentlogin')
    try:
        student = models.student_register.objects.get(student_id=request.session['student_id'])
    except models.student_register.DoesNotExist:
        return redirect('studentlogin')
    leave = models.student_leave.objects.filter(student=student)
    return render(request, 'st_leavelist.html', {'leave': leave})





def leave_delete(request, id):
    leave = get_object_or_404(models.student_leave, id=id)
    if leave.status != 'pending':
        messages.error(request, "Only pending leaves can be cancelled.")
        return redirect('st_leavelist')
    leave.delete()
    return redirect('st_leavelist')


def leave_edit(request, id):
    leave = get_object_or_404(models.student_leave, id=id)
    if leave.status != 'pending':
        messages.error(request, "Only pending leaves can be edited.")
        return redirect('st_leavelist')
    teachers = models.teacher_register.objects.filter(status="approved")

    if request.method == "POST":
        leave.teacher_id = request.POST.get("teacher")
        leave.leave_type = request.POST.get("leave_type")
        leave.start_date = request.POST.get("start_date")
        leave.end_date = request.POST.get("end_date")
        leave.description = request.POST.get("description")
        leave.save()

        return redirect('st_leavelist')

    return render(request, 'leave_edit.html', {
        'leave': leave,
        'teachers': teachers
    })




from django.shortcuts import render, redirect, get_object_or_404
from .models import student_leave, teacher_register

def teacher_leave_list(request):

    # Get logged-in teacher safely
    teacher_id = request.session.get('teacher_id')
    if not teacher_id:
        return redirect('teacherlogin')

    teacher = get_object_or_404(teacher_register, teacher_id=teacher_id)

    # Base queryset
    leaves = student_leave.objects.filter(teacher=teacher)

    # ---- SORTING ----
    sort = request.GET.get('sort')

    if sort == 'oldest':
        leaves = leaves.order_by('start_date')
    else:
        # Default: latest first
        leaves = leaves.order_by('-start_date')

    # ---- DATE FILTER ----
    start = request.GET.get('start')
    end = request.GET.get('end')

    if start and end:
        leaves = leaves.filter(start_date__range=[start, end])

    context = {
        'leaves': leaves,
        'selected_sort': sort,
        'start': start,
        'end': end
    }

    return render(request, 'teacher_leave_list.html', context)


def approve_leave(request, leave_id):
    if 'teacher_id' not in request.session:
        return redirect('teacherlogin')
    teacher = get_object_or_404(models.teacher_register, teacher_id=request.session['teacher_id'])
    leave = get_object_or_404(models.student_leave, id=leave_id, teacher=teacher)
    leave.status = 'approved'
    leave.save()
    models.Alerts.objects.create(
        student=leave.student,
        message=f"Your {leave.get_leave_type_display()} leave ({leave.start_date} to {leave.end_date}) has been approved."
    )
    return redirect('teacher_leave_list')


def reject_leave(request, leave_id):
    if 'teacher_id' not in request.session:
        return redirect('teacherlogin')
    teacher = get_object_or_404(models.teacher_register, teacher_id=request.session['teacher_id'])
    leave = get_object_or_404(models.student_leave, id=leave_id, teacher=teacher)
    leave.status = 'rejected'
    leave.save()
    models.Alerts.objects.create(
        student=leave.student,
        message=f"Your {leave.get_leave_type_display()} leave ({leave.start_date} to {leave.end_date}) has been rejected."
    )
    return redirect('teacher_leave_list')
from django.shortcuts import render, redirect, get_object_or_404
from .models import teacher_leave, teacher_register



def teacher_apply_leave(request):
    if 'teacher_id' not in request.session:
        return redirect('teacherlogin')
    tid = request.session['teacher_id']
    teacher = get_object_or_404(teacher_register, teacher_id=tid)

    if request.method == "POST":
        leave_type = request.POST.get('leave_type')
        start_date = request.POST.get('start_date')
        end_date = request.POST.get('end_date')
        description = request.POST.get('description')

        teacher_leave.objects.create(
            teacher=teacher,
            leave_type=leave_type,
            start_date=start_date,
            end_date=end_date,
            description=description
        )

        return redirect('view_teacher_leaves')

    return render(request, 'teacher_apply_leave.html')


def view_teacher_leaves(request):
    if 'teacher_id' not in request.session:
        return redirect('teacherlogin')
    tid = request.session['teacher_id']
    teacher = get_object_or_404(teacher_register, teacher_id=tid)

    leaves = teacher_leave.objects.filter(teacher=teacher)

    # Sorting
    sort = request.GET.get('sort')
    if sort == 'oldest':
        leaves = leaves.order_by('start_date')
    else:
        leaves = leaves.order_by('-start_date')  # default latest

    # Date range filter
    start = request.GET.get('start')
    end = request.GET.get('end')

    if start and end:
        leaves = leaves.filter(start_date__range=[start, end])

    context = {
        'leaves': leaves,
        'selected_sort': sort,
        'start': start,
        'end': end
    }

    return render(request, 'view_teacher_leaves.html', context)


def adminstdleavelist(request):
    if 'adminusername' not in request.session:
        return redirect('adminlogin')
    leave=models.student_leave.objects.all()
    return render(request,'adminstdleavelist.html',{'leave':leave})

def delete_student_leave(request, id):
    leave = get_object_or_404(models.student_leave, id=id)
    leave.delete()
    return redirect('adminstdleavelist')



# import json
# from django.shortcuts import render

def capture_page(request):
    return render(request, 'capture.html')


@csrf_exempt
@require_http_methods(["POST"])
def analyze_frames(request):
    try:
        data = json.loads(request.body)
        frames = data.get('frames', [])
        
        if not frames or len(frames) < 2:
            return JsonResponse({'success': False, 'error': 'Minimum 2 frames required'}, status=400)
        
        result = analyzer.full_analysis(frames)
        return JsonResponse(result)
        
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'error': 'Invalid JSON data'}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def quick_analyze(request):
    try:
        data = json.loads(request.body)
        frame = data.get('frame', '')
        if not frame:
            return JsonResponse({'success': False, 'error': 'No frame received'}, status=400)
        
        image = analyzer.base64_to_cv2(frame)
        if image is None:
            return JsonResponse({'success': False, 'error': 'Invalid image data'}, status=400)
        
        score, _ = analyzer.get_face_quality_score(image)
        head_movement = analyzer.detect_head_movement(image)
        left_eye, right_eye = analyzer.detect_eye_state(image)
        mouth_open = analyzer.detect_mouth_state(image)
        
        return JsonResponse({
            'success': True,
            'face_detected': score > 0.3,
            'quality_score': round(score, 3),
            'facial_states': {
                'eyes_status': analyzer._get_eyes_status(left_eye, right_eye),
                'mouth_open': mouth_open,
                'head_movement': head_movement
            }
        })
        
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)
    
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Complaint


def register_complaint(request):
    student_id = request.session.get('student_id')

    if not student_id:
        return redirect('studentlogin')

    try:
        user = models.student_register.objects.get(student_id=student_id)
    except models.student_register.DoesNotExist:
        return redirect('studentlogin')

    teachers = models.teacher_register.objects.all()

    if request.method == 'POST':
        teacher_id = request.POST.get('teacher')
        complaint_type = request.POST.get('complaint_type')
        description = request.POST.get('description')

        try:
            teacher = models.teacher_register.objects.get(id=teacher_id)
        except models.teacher_register.DoesNotExist:
            return redirect('studenthome')

        models.Complaint.objects.create(
            user=user,
            teacher=teacher,
            complaint_type=complaint_type,
            description=description,
        )

        return redirect('studenthome')

    return render(request, 'complaint_form.html', {
        'teachers': teachers
    })

def complain_list(request):
    complaints = models.Complaint.objects.all()
    return render(request, 'view_complaints.html', {'complaints': complaints})


def view_complaints(request):
    complaints = Complaint.objects.all().order_by('-created_at')
    return render(request, 'view_complaints.html', {'complaints': complaints})


def read_complaint(request, complaint_id):
    complaint = get_object_or_404(Complaint, id=complaint_id)

    if not complaint.is_seen:
        complaint.is_seen = True
        complaint.save()

    return render(request, 'read_complaints.html', {'complaint': complaint})



from django.shortcuts import render, redirect
from . import models

from django.core.files.base import ContentFile
from django.utils import timezone

#
# def mark_attendance(request):
#     result = None
#     today = timezone.localdate()  # get current date
#
#     if request.method == "POST":
#         print(1)
#         student_id = request.POST.get("student_id")
#         image_data = request.POST.get("image")
#
#         if not image_data:
#             result = "No image captured. Please capture before submitting."
#         else:
#             try:
#                 student = models.student_register.objects.get(id=student_id)
#             except models.student_register.DoesNotExist:
#                 result = "Selected student not found."
#             # else:
#             #     try:
#             format, imgstr = image_data.split(';base64,')
#             image_file = ContentFile(base64.b64decode(imgstr), name='capture.jpg')
#             verify = DeepFace.verify(
#                     img1_path=student.image.path,
#                     img2_path=image_file,
#                     enforce_detection=True
#                 )
#
#             if verify["verified"]:
#                 print(2)
#                 attendance.status = "Present"
#                 attendance.save()
#                 result = "Present"
#             else:
#
#                 result = "Absent"
#             print(3)
#
#             print(result)


                # except Exception as e:
                #         result = "Face not detected"
                #

                # else:
                #     # Check if attendance for today already exists
                #     attendance, created = models.Student_Attendance.objects.get_or_create(
                #         student=student,
                #         date=today,
                #         defaults={'status': 'Pending', 'captured_image': image_file}
                #     )
                #
                #     if not created:
                #         # If attendance already exists, update the captured image and reset status to Pending
                #         attendance.captured_image = image_file
                #         attendance.status = "Pending"
                #         attendance.save()
                #         result = "Attendance updated for today. Pending verification by teacher."
                #     else:
                #         result = "Attendance captured for today. Pending verification by teacher."

    # students = models.student_register.objects.all()
    # return render(request, "attendance.html", {
    #     "students": students,
    #     "result": result
    # })

from django.shortcuts import render, redirect
from . import models
import base64
from django.core.files.base import ContentFile
from django.utils import timezone

# def mark_attendance(request):
#     result = None
#     today = timezone.localdate()  # get current date
#
#     if request.method == "POST":
#         student_id = request.POST.get("student_id")
#         image_data = request.POST.get("image")
#
#         if not image_data:
#             result = "No image captured. Please capture before submitting."
#         else:
#             try:
#                 student = models.student_register.objects.get(id=student_id)
#             except models.student_register.DoesNotExist:
#                 result = "Selected student not found."
#             else:
#                 try:
#                     format, imgstr = image_data.split(';base64,')
#                     image_file = ContentFile(base64.b64decode(imgstr), name='capture.jpg')
#                 except ValueError:
#                     result = "Invalid image format."
#                 else:
#                     # Check if attendance for today already exists
#                     attendance, created = models.Student_Attendance.objects.get_or_create(
#                         student=student,
#                         date=today,
#                         defaults={'status': 'Pending', 'captured_image': image_file}
#                     )
#
#                     if not created:
#                         # If attendance already exists, update the captured image and reset status to Pending
#                         attendance.captured_image = image_file
#                         attendance.status = "Pending"
#                         attendance.save()
#                         result = "Attendance updated for today. Pending verification by teacher."
#                     else:
#                         result = "Attendance captured for today. Pending verification by teacher."
#
#     students = models.student_register.objects.all()
#     return render(request, "attendance.html", {
#         "students": students,
#         "result": result
#     })
# import json
# def mark_attendance(request):
#     result = None
#     today = timezone.localdate()
#
#     course = request.GET.get("course")
#     semester = request.GET.get("semester")
#     print(course,semester,"------------ascss")
#     if request.method == "POST":
#         # ✅ POST data from form
#         course = request.POST.get("course")
#         semester = request.POST.get("semester")
#         image_data = request.POST.get("image")
#
#         print("COURSE:", course)
#         print("SEM:", semester)
#         student = models.student_register.objects.filter(
#             course=course,
#             semester=semester,
#             verified=True
#         ).first()
#
#         if not image_data:
#             result = "No image captured. Please capture before submitting."
#         else:
#             try:
#                 format, imgstr = image_data.split(';base64,')
#                 image_file = ContentFile(
#                     base64.b64decode(imgstr),
#                     name=f"attendance_{today}.jpg"
#                 )
#             except ValueError:
#                 result = "Invalid image format."
#             else:
#                 format, imgstr = image_data.split(';base64,')
#                 image_file = ContentFile(base64.b64decode(imgstr), name='capture.jpg')
#                 verify = DeepFace.verify(
#                     img1_path=student.image.path,
#                     img2_path=image_file,
#                     enforce_detection=True
#                 )
#
#                 if verify["verified"]:
#                     print(2)
#                     attendance.status = "Present"
#                     attendance.save()
#                     result = "Present"
#                 else:
#
#                     result = "Absent"
#                 print(3)
#
#                 print(result)
                # ✅ TAKE FIRST 5 STUDENTS
                # students = models.student_register.objects.filter(
                #     course=course,
                #     semester=semester,
                #     verified=True
                # ).order_by("id")[:5]


    #             for student in students:
    #                 attendance, created = models.Student_Attendance.objects.get_or_create(
    #                     student=student,
    #                     date=today,
    #                     defaults={
    #                         "status": "Pending",
    #                         "captured_image": image_file
    #                     }
    #                 )
    #
    #                 if not created:
    #                     attendance.captured_image = image_file
    #                     attendance.status = "Pending"
    #                     attendance.save()
    #
    #             result = "Attendance image updated for first 5 students (Pending verification)."
    #
    # students = models.student_register.objects.all()

    # return render(request, "attendance.html", {
    #     "course": course,
    #     "semester": semester,
    #     "result": result
    # })


from django.core.files.base import ContentFile


# -------------------------------------------------
# SETTINGS (tune here)
# -------------------------------------------------
MODEL = "Facenet512"          # best accuracy
DETECTOR = "retinaface"       # better detection
THRESHOLD = 0.65              # 0.6–0.7 works well
# -------------------------------------------------


# ---------- helper: embedding ----------
# def get_embedding(img_path_or_file):
#     rep = DeepFace.represent(
#         img_path=img_path_or_file,
#         model_name=MODEL,
#         detector_backend=DETECTOR,
#         enforce_detection=False
#     )
#     return np.array(rep[0]["embedding"])
#
#
# # ---------- helper: cosine similarity ----------
# def cosine(a, b):
#     return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


# =================================================
# MAIN LOGIC
# =================================================
# ---------------------------------------
# ================================
# AI FACE MATCH HELPERS (DEBUG)
# ================================

def get_embedding(img):
    print("\n[EMBED] Generating embedding for:", img)

    rep = DeepFace.represent(
        img_path=img,
        model_name=MODEL,
        detector_backend=DETECTOR,
        enforce_detection=False
    )

    emb = np.array(rep[0]["embedding"])
    print("[EMBED] Vector length:", len(emb))

    return emb


def cosine(a, b):
    score = np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
    return score

import numpy as np

def match_students(students, image_file):
    print("\n========== IDENTITY SCAN START ==========")
    
    # Use a slightly more forgiving threshold for webcam environments
    # 0.50 - 0.55 is usually good for desktop webcams
    THRESHOLD = 0.55 

    try:
        group_emb = get_embedding(image_file)
        # Ensure embedding is a flat numpy array
        group_emb = np.array(group_emb).flatten()
    except Exception as e:
        print(f"[ERROR] Embedding generation failed: {e}")
        return None

    best_student = None
    best_score = -1 # Start lower than 0 for cosine range

    for student in students:
        if not student.embedding:
            continue

        # Convert DB list/string to numpy array
        student_emb = np.array(student.embedding).flatten()

        # Calculation: Ensure both are same shape
        if group_emb.shape == student_emb.shape:
            # Cosine similarity logic
            dot_product = np.dot(group_emb, student_emb)
            norm_a = np.linalg.norm(group_emb)
            norm_b = np.linalg.norm(student_emb)
            score = dot_product / (norm_a * norm_b)
        else:
            score = 0
            print(f"[WARN] Shape mismatch for student {student.id}")

        if score > best_score:
            best_score = score
            best_student = student

    print(f"[RESULT] Top Candidate: {best_student.name if best_student else 'None'} | Score: {round(best_score, 4)}")

    if best_score >= THRESHOLD:
        print(f"[MATCH] SUCCESS: Identified {best_student.name}")
        return best_student

    print(f"[MATCH] FAILURE: Score {round(best_score, 4)} below Threshold {THRESHOLD}")
    return None












#--------------------------------------------------------------------












import json
import base64
from django.http import JsonResponse
from django.core.files.base import ContentFile
from django.utils import timezone
from . import models


from django.shortcuts import render
from datetime import date
from .models import student_register, Student_Attendance, TimetableHour

def mark_attendance(request):
    print("\n\n=========== ATTENDANCE REQUEST ===========")

    # Get parameters from GET (sent by JS)
    course = request.GET.get("course")
    semester = request.GET.get("semester")
    hour_id = request.GET.get("hour_id")  # ← NEW: the timetable hour ID

    print("[GET] course:", course)
    print("[GET] semester:", semester)
    print("[GET] hour_id:", hour_id)

    today = timezone.localdate()

    # Validate timetable hour if provided
    timetable_hour = None
    if hour_id:
        try:
            timetable_hour = TimetableHour.objects.get(
                id=hour_id,
                timetable__course=course,
                timetable__semester=semester,
                date=today
            )
            print("[VALID] Found timetable hour:", timetable_hour.id, "Hour:", timetable_hour.hour)
        except TimetableHour.DoesNotExist:
            print("[ERROR] Invalid or mismatched timetable hour ID")
            timetable_hour = None

    if request.method == "POST":
        print("\n[POST] Attendance submission received")

        try:
            data = json.loads(request.body)
            images = data.get("images", [])
            # Optional: course/semester can also come from POST if you want
            course = data.get("course") or course
            semester = data.get("semester") or semester

            print("[DATA] images received:", len(images))
            print("[DATA] course:", course)
            print("[DATA] semester:", semester)
            print("[DATA] today:", today)

            if not course or not semester:
                return JsonResponse({"status": "error", "message": "Missing course or semester"}, status=400)

            students = student_register.objects.filter(
                course=course,
                semester=semester,
            )
            print("[DB] Students found:", students.count())

            marked_students = []

            for idx, image_data in enumerate(images, start=1):
                print(f"\n---- Processing Image {idx} ----")

                try:
                    format, imgstr = image_data.split(";base64,")
                    image_file = ContentFile(
                        base64.b64decode(imgstr),
                        name=f"capture_{idx}.jpg"
                    )
                    print("[IMG] Base64 decoded successfully")
                except Exception as e:
                    print("[ERROR] Base64 decode failed:", e)
                    continue

                # Face matching logic (your existing function)
                matched_student = match_students(students, image_file)

                if matched_student:
                    print("[ATTENDANCE] Marking PRESENT for:", matched_student.name)

                    # Save attendance tied to the specific timetable hour (if available)
                    attendance, created = Student_Attendance.objects.get_or_create(
                        student=matched_student,
                        date=today,
                        timetable_hour=timetable_hour,  # ← This is the key fix
                        defaults={"captured_image": image_file, "status": "Pending"}
                    )

                    attendance.status = "Present"
                    attendance.captured_image = image_file
                    attendance.save()

                    marked_students.append(matched_student.name)
                else:
                    print("[ATTENDANCE] No student matched for this image")

            print("\n========== FINAL RESULT ==========")
            print("[MARKED STUDENTS]:", marked_students)

            return JsonResponse({
                "status": "success",
                "marked": marked_students,
                "hour_id": hour_id if hour_id else None
            })

        except json.JSONDecodeError:
            return JsonResponse({"status": "error", "message": "Invalid JSON"}, status=400)
        except Exception as e:
            print("[CRITICAL ERROR]", str(e))
            return JsonResponse({"status": "error", "message": str(e)}, status=500)

    print("[RENDER] Opening attendance page")

    return render(request, "attendance.html", {
        "course": course,
        "semester": semester,
        "hour_id": hour_id,  # Pass to template if needed (e.g. hidden input)
    })

def list_attendance(request):
    student=models.Student_Attendance.objects.select_related(
        'student',          # for student.name
        'timetable_hour'    # for timetable_hour.hour
    ).order_by('-date')
    return render(request,'list_attendance.html',{'student':student})


def update_attendance_status(request, attendance_id, status):
    try:
        attendance = models.Student_Attendance.objects.get(id=attendance_id)
    except models.Student_Attendance.DoesNotExist:
        return redirect('list_attendance')
    if status in ["Present", "Absent"]:
        attendance.status = status
        attendance.save()
    return redirect('list_attendance')




from .models import Assessment, teacher_register

def add_assessment(request):
    teacher_id = request.session['teacher_id']
    try:
        teacher = teacher_register.objects.get(teacher_id=teacher_id)
    except teacher_register.DoesNotExist:
        return render(request, 'error.html', {'message': 'Teacher not found'})

    if request.method == "POST":
        title = request.POST.get('title')
        description = request.POST.get('description')
        link = request.POST.get('link')
        semester = request.POST.get('semester')
        course = request.POST.get('course')

        Assessment.objects.create(
            title=title,
            description=description,
            link=link,
            teacher=teacher,
            semester=semester,
            course=course
        )
        return redirect('assessment_list')

    return render(request, 'add_assessment.html', {'teacher': teacher})

def assessment_list(request):
    assess = Assessment.objects.all()
    return render(request,'assessment_list.html',{'a':assess})

def std_assessments(request):
    sid = request.session['student_id']
    std = student_register.objects.get(student_id=sid)
    sem = std.semester
    course = std.course
    a = Assessment.objects.filter(semester=sem, course=course)
    return render(request,'std_assessments.html',{'a':a})
def delete_a(request,id):
    a = Assessment.objects.get(id=id)
    a.delete()
    return redirect('assessment_list')

def add_assessment_result(request):
    """Teacher adds an AssessmentResult for a student."""
    teacher_id = request.session.get('teacher_id')
    try:
        teacher = teacher_register.objects.get(teacher_id=teacher_id)
    except teacher_register.DoesNotExist:
        return render(request, 'error.html', {'message': 'Teacher not found'})

    # assessments created by this teacher
    assessments = Assessment.objects.filter(teacher=teacher)

    if request.method == 'POST':
        assessment_id = request.POST.get('assessment_id')
        student_id = request.POST.get('student_id')
        marks_obtained = request.POST.get('marks_obtained')
        out_of = request.POST.get('out_of')
        feedback = request.POST.get('feedback')

        try:
            assessment = Assessment.objects.get(id=assessment_id, teacher=teacher)
            student = student_register.objects.get(id=student_id)
            m_obtained = float(marks_obtained)
            m_out_of = float(out_of)
            if m_obtained > m_out_of:
                messages.error(request, f'Marks obtained ({m_obtained}) cannot exceed total marks ({m_out_of}).')
            elif m_obtained < 0 or m_out_of <= 0:
                messages.error(request, 'Marks values must be positive.')
            else:
                models.AssessmentResult.objects.create(
                    assessment=assessment,
                    student=student,
                    marks_obtained=m_obtained,
                    out_of_marks=m_out_of,
                    feedback=feedback
                )
                messages.success(request, 'Assessment result added successfully!')
                return redirect('assessment_result_list')
        except Assessment.DoesNotExist:
            messages.error(request, 'Assessment not found')
        except student_register.DoesNotExist:
            messages.error(request, 'Student not found')
        except ValueError:
            messages.error(request, 'Invalid marks value')

    return render(request, 'add_assessment_result.html', {'assessments': assessments})


def get_students_by_assessment(request):
    """AJAX endpoint: return students for an assessment's course+semester"""
    aid = request.GET.get('assessment_id')
    try:
        assessment = Assessment.objects.get(id=aid)
    except Exception:
        return JsonResponse([], safe=False)

    students = student_register.objects.filter(course=assessment.course, semester=assessment.semester).values('id', 'name', 'student_id')
    return JsonResponse(list(students), safe=False)


def assessment_result_list(request):
    results = models.AssessmentResult.objects.select_related('assessment', 'student').order_by('-date_recorded')

    # optional: restrict to teacher's assessments
    teacher_id = request.session.get('teacher_id')
    if teacher_id:
        try:
            teacher = teacher_register.objects.get(teacher_id=teacher_id)
            my_assessments = Assessment.objects.filter(teacher=teacher).values_list('id', flat=True)
            results = results.filter(assessment__id__in=my_assessments)
        except Exception:
            pass

    return render(request, 'assessment_result_list.html', {'results': results})


def edit_assessment_result(request, result_id):
    try:
        result = models.AssessmentResult.objects.select_related('assessment', 'student').get(id=result_id)
    except models.AssessmentResult.DoesNotExist:
        messages.error(request, 'Result record not found')
        return redirect('assessment_result_list')

    if request.method == 'POST':
        m_obtained = float(request.POST.get('marks_obtained'))
        m_out_of = float(request.POST.get('out_of'))
        if m_obtained > m_out_of:
            messages.error(request, f'Marks obtained ({m_obtained}) cannot exceed total marks ({m_out_of}).')
        elif m_obtained < 0 or m_out_of <= 0:
            messages.error(request, 'Marks values must be positive.')
        else:
            result.marks_obtained = m_obtained
            result.out_of_marks = m_out_of
            result.feedback = request.POST.get('feedback')
            result.save()
            messages.success(request, 'Result updated')
            return redirect('assessment_result_list')

    return render(request, 'edit_assessment_result.html', {'result': result})


def delete_assessment_result(request, result_id):
    try:
        res = models.AssessmentResult.objects.get(id=result_id)
        res.delete()
        messages.success(request, 'Result deleted')
    except models.AssessmentResult.DoesNotExist:
        messages.error(request, 'Result not found')
    return redirect('assessment_result_list')

def add_lessonplan(request):
    teacher_id = request.session.get('teacher_id')
    try:
        teacher = teacher_register.objects.get(teacher_id=teacher_id)
    except teacher_register.DoesNotExist:
        return render(request, 'error.html', {'message': 'Teacher not found'})

    if request.method == "POST":
        subject = request.POST.get('subject')
        course = request.POST.get('course')
        date = request.POST.get('date')
        note = request.POST.get('note')

        models.LessonPlan.objects.create(
            teacher=teacher,
            subject=subject,
            course=course,
            date=date,
            note=note
        )
        messages.success(request, 'Lesson plan added successfully!')
        return redirect('lessonplan_list')

    return render(request, 'add_lessonplan.html', {'teacher': teacher})

def lessonplan_list(request):
    lessonplans = models.LessonPlan.objects.all().select_related('teacher').order_by('-date_created')
    return render(request, 'lessonplan_list.html', {'lessonplans': lessonplans})

def student_attendance_view(request):
    # assuming student id is stored in session
    student_id = request.session.get('student_id')
    if not student_id:
        return redirect('studentlogin')

    student = student_register.objects.filter(student_id=student_id).first()
    if not student:
        return redirect('studentlogin')
    attendance_records = models.Student_Attendance.objects.filter(
        student=student
    ).order_by("-date")

    total_classes = attendance_records.filter(status__in=['Present', 'Absent']).count()
    present_count = attendance_records.filter(status='Present').count()

    percentage = 0
    if total_classes > 0:
        percentage = round((present_count / total_classes) * 100, 2)

    return render(request, "student_attendance.html", {
        "student": student,
        "attendance": attendance_records,
        "total": total_classes,
        "present": present_count,
        "percentage": percentage
    })



def teacher_leave_admin_list(request):
    # Add admin check if needed (e.g. if 'adminusername' in session)
    if 'adminusername' not in request.session:
        return redirect('adminlogin')  # or your admin login

    leaves = teacher_leave.objects.all().order_by('-start_date')

    return render(request, 'teacher_leave_admin_list.html', {
        'leaves': leaves
    })

# Approve leave (admin)
def approve_teacher_leave(request, leave_id):
    if 'adminusername' not in request.session:
        return redirect('adminlogin')

    leave = get_object_or_404(teacher_leave, id=leave_id)
    leave.status = 'approved'
    leave.save()

    messages.success(request, f"Leave approved for {leave.teacher.name}.")
    return redirect('teacher_leave_admin_list')

# Reject leave (admin)
def reject_teacher_leave(request, leave_id):
    if 'adminusername' not in request.session:
        return redirect('adminlogin')

    leave = get_object_or_404(teacher_leave, id=leave_id)
    leave.status = 'rejected'
    leave.save()

    messages.success(request, f"Leave rejected for {leave.teacher.name}.")
    return redirect('teacher_leave_admin_list')

# Optional: Teacher deletes their own pending leave
def delete_teacher_leave(request, leave_id):
    if 'teacher_id' not in request.session:
        return redirect('teacherlogin')

    leave = get_object_or_404(teacher_leave, id=leave_id, teacher__teacher_id=request.session['teacher_id'])

    if leave.status != 'pending':
        messages.error(request, "Only pending leaves can be deleted.")
    else:
        leave.delete()
        messages.success(request, "Your leave application was deleted.")

    return redirect('teacher_leave_list')



from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render


try:
    mp_face_mesh = mp.solutions.face_mesh
    face_mesh = mp_face_mesh.FaceMesh(
        static_image_mode=False,
        max_num_faces=1,
        refine_landmarks=False,
        min_detection_confidence=0.5
    )
except Exception as _mp_err:
    print(f"Warning: MediaPipe FaceMesh init failed (attention tracking unavailable): {_mp_err}")
    face_mesh = None
# Add this to your existing views.py
def attention_capture_page(request):
    """Renders the actual tracking page"""
    return render(request, 'attentioncapture.html')
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

# --- THE CLASS (Logic Only) ---

from django.core.files.base import ContentFile
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from . import models

# Initialize MediaPipe Face Mesh globally for efficiency
try:
    mp_face_mesh = mp.solutions.face_mesh
    face_mesh = mp_face_mesh.FaceMesh(
        static_image_mode=False,
        max_num_faces=1,
        refine_landmarks=False,
        min_detection_confidence=0.5
    )
except Exception as _mp_err:
    print(f"Warning: MediaPipe FaceMesh init failed (attention tracking unavailable): {_mp_err}")
    face_mesh = None


from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.files.base import ContentFile
from . import models 
from django.utils import timezone
from datetime import timedelta
from .models import Alerts

# --- ANALYZER CLASS ---
# --- THE VIEW ---
from django.utils import timezone
from datetime import timedelta
from .models import Alerts
from django.views.decorators.csrf import csrf_exempt

ALERT_COOLDOWN = 30  # seconds

def can_create_alert(student):
    last_alert = Alerts.objects.filter(student=student).order_by('-created_at').first()

    if not last_alert:
        return True

    time_diff = timezone.now() - last_alert.created_at
    return time_diff.total_seconds() > ALERT_COOLDOWN

from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def analyze_behavior(request):
    if request.method != "POST":
        return JsonResponse({'success': False}, status=405)
    try:
        data = json.loads(request.body)
        frames = data.get('frames', [])
        known_id = data.get('student_id')
        eye_closed_duration = data.get('eye_closed_duration', 0) # Duration in seconds
        student = None
        # 1. IDENTITY PHASE: Run only if we don't know who this is yet
        if known_id and known_id != "null":
            student = models.student_register.objects.filter(id=known_id).first()
        else:
            if not frames:
                return JsonResponse({'success': False, 'msg': 'No frames provided'})
            # Face recognition logic
            imgstr = frames[0].split(';base64,')[1]
            temp_file = ContentFile(base64.b64decode(imgstr), name='temp.jpg')
            students_pool = models.student_register.objects.filter(
                course=data.get('course'),
                semester=data.get('semester')
            )
            # match_students is your existing global function
            student = match_students(students_pool, temp_file)
        if not student:
            return JsonResponse({'success': False, 'msg': 'User not identified'})
        # 2. ANALYSIS PHASE: Calculate metrics for the batch
        all_scores = []
        latest_m = {"eyes": "Open", "mouth": "Closed", "position": "Forward"}
        eyes_closed_count = 0
        for f in frames:
            try:
                img = analyzer.base64_to_cv2(f)
                if img is None:
                    continue
                m = analyzer.get_attention_metrics(img)
                if m:
                    score = m.get('score', 60)
                    all_scores.append(score)
                    latest_m = m
                    if m.get('eyes') == 'Closed':
                        eyes_closed_count += 1
            except Exception as frame_error:
                # Skip frames that fail to process (silently)
                continue
        # Calculate average with better defaults
        if all_scores:
            avg_score = int(sum(all_scores) / len(all_scores))
        else:
            avg_score = 70 # Default to better score if no valid frames
        # 3. DATA PERSISTENCE: Save to the Attention log table
        models.Attention.objects.create(
            student=student,
            attention=avg_score
        )
        # 4. GENERATE ALERTS based on behavior
        alerts_created = []

        try:

            if can_create_alert(student):

                if avg_score < 30:
                    msg = f"{student.name}'s attention is very low!"
                    models.Alerts.objects.create(student=student, message=msg)
                    alerts_created.append(msg)

                elif eye_closed_duration > 2:
                    msg = f"{student.name}'s eyes have been closed for a long time ({int(eye_closed_duration)}s)"
                    models.Alerts.objects.create(student=student, message=msg)
                    alerts_created.append(msg)

                elif len(all_scores) > 3 and eyes_closed_count >= len(all_scores) * 0.7:
                    msg = f"{student.name} appears to be sleeping!"
                    models.Alerts.objects.create(student=student, message=msg)
                    alerts_created.append(msg)

                elif latest_m.get('mouth') == 'Open':
                    msg = f"{student.name} is yawning frequently"
                    models.Alerts.objects.create(student=student, message=msg)
                    alerts_created.append(msg)

                elif latest_m.get('position') == 'Away':
                    msg = f"{student.name} is looking away frequently"
                    models.Alerts.objects.create(student=student, message=msg)
                    alerts_created.append(msg)

        except Exception as alert_error:
            print("Alert error:", alert_error)
            pass
        return JsonResponse({
            'success': True,
            'student_id': student.id,
            'student_name': student.name,
            'attention_score': avg_score,
            'metrics': latest_m,
            'suggestions': [get_teaching_suggestion(a) for a in alerts_created],
            'alerts': alerts_created  
                        })
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JsonResponse({'success': False, 'error': str(e)}, status=500)
from django.shortcuts import render, get_object_or_404
from .models import student_register, Attention, teacher_register
import json
from django.db.models import Count, Q, F, Case, When, Value, FloatField, ExpressionWrapper
import json

from django.db.models import Count, Q, F, Case, When, Value, FloatField, ExpressionWrapper
import json

import json
from django.utils import timezone
from datetime import timedelta
from .models import Alerts
def get_teaching_suggestion(message):
    message = message.lower()

    if "attention is very low" in message:
        return "Try asking questions or starting a quick class discussion to re-engage students."

    elif "eyes have been closed" in message:
        return "Students may be tired. Consider a short break or interactive activity."

    elif "sleeping" in message:
        return "Energy in the room seems low. Try a quick energizer or change teaching pace."

    elif "yawning" in message:
        return "Students may be losing focus. Use storytelling or real-life examples."

    elif "looking away" in message:
        return "Students may be distracted. Try direct questioning or calling their name."

    return "Monitor engagement and adjust teaching strategy."

def view_class_details(request, course, semester):
    students = student_register.objects.filter(
        course=course,
        semester=semester
    ).annotate(
        total_days=Count('student_attendance', filter=Q(student_attendance__status__in=['Present','Absent'])),
        present_days=Count(
            'student_attendance',
            filter=Q(student_attendance__status='Present')
        ),
        calc_attendance=ExpressionWrapper(
            Case(
                When(total_days=0, then=Value(0.0)),
                default=F('present_days') * 100.0 / F('total_days'),
                output_field=FloatField()
            ),
            output_field=FloatField()
        )
    ).order_by('name')

    student_data = []
    total_class_attention = 0

    for s in students:
        history = Attention.objects.filter(student=s).order_by('-created_at')[:10]
        history = list(reversed(history))

        scores = [a.attention for a in history]
        dates = [a.created_at.strftime('%H:%M') for a in history]

        avg = sum(scores) // len(scores) if scores else 0
        total_class_attention += avg

        # ✅ IMPORTANT: keep "info": s
        student_data.append({
            'info': s,                      # ← REQUIRED for template
            'attendance_percent': s.calc_attendance,
            'current_attention': avg,
            'initial_scores': json.dumps(scores),
            'dates_json': json.dumps(dates),
        })

    avg_class_attention = total_class_attention // len(students) if students else 0
    alerts = Alerts.objects.filter(
    student__course=course,
    student__semester=semester
    ).order_by('-created_at')[:10]

    context = {
        'course': course,
        'semester': semester,
        'student_data': student_data,
        'students': student_data,   # ← used in cards
        'class_avg': avg_class_attention,
        'total_present': students.count(),
        'alerts': alerts
    }

    return render(request, 'class_details.html', context)

# yourapp/views.py
import json
import os
from pathlib import Path
from django.shortcuts import render
from django.conf import settings
from django.http import HttpResponse
from google import genai
from google.genai import types as genai_types
import PyPDF2
from io import BytesIO

GEMINI_API_KEY = getattr(settings, 'GEMINI_API_KEY', '')
GEMINI_MODEL = getattr(settings, 'GEMINI_MODEL', 'gemini-2.0-flash')

gemini_client = genai.Client(api_key=GEMINI_API_KEY)

def extract_text_from_pdf(file_obj):
    """file_obj is InMemoryUploadedFile"""
    text = ""
    try:
        pdf_reader = PyPDF2.PdfReader(BytesIO(file_obj.read()))
        for page in pdf_reader.pages:
            page_text = page.extract_text() or ""
            text += page_text + "\n\n"
        return text.strip()
    except Exception as e:
        return f"[PDF extraction error: {str(e)}]"

def generate_quiz(text: str, num_questions=20):
    if not text or len(text.strip()) < 200:
        return None, "Document is too short or empty."

    # Keep truncation tight to avoid rate limits / 413 errors
    MAX_INPUT_CHARS = 40000   # safe for most on-demand tiers (~8-12k tokens)
    if len(text) > MAX_INPUT_CHARS:
        text = text[:MAX_INPUT_CHARS] + "\n\n[Document truncated — only beginning used for quiz generation.]"

    prompt = f"""You are a strict quiz generator. CRITICAL: You MUST vary the correct answers (A, B, C, D).

Create **EXACTLY {num_questions}** multiple-choice questions from the text below.

CRITICAL RULES:
1. Generate EXACTLY {num_questions} questions. NO MORE, NO LESS.
2. Each question has EXACTLY 4 options labeled A, B, C, D.
3. Each question has EXACTLY ONE correct answer.
4. VARY the correct answers: Do NOT make all answers "A". Distribute across A, B, C, D.
5. First 5 questions: answers should be A, B, C, D, A (in that order)
6. Then rotate: B, C, D, A, B, C, D, A... for remaining questions.
7. Questions must test real understanding from the text.
8. Options must be plausible but only one correct.
9. Output ONLY valid JSON array. No markdown, no ```json, no text outside brackets.

CORRECT EXAMPLES (note the varied "correct" field):
[
  {{"question": "What is question 1?", "options": ["A. answer1", "B. answer2", "C. answer3", "D. answer4"], "correct": "A"}},
  {{"question": "What is question 2?", "options": ["A. answer1", "B. answer2", "C. answer3", "D. answer4"], "correct": "B"}},
  {{"question": "What is question 3?", "options": ["A. answer1", "B. answer2", "C. answer3", "D. answer4"], "correct": "C"}},
  {{"question": "What is question 4?", "options": ["A. answer1", "B. answer2", "C. answer3", "D. answer4"], "correct": "D"}}
]

Text:
{text}
"""

    try:
        response = gemini_client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config=genai_types.GenerateContentConfig(
                system_instruction="You are a JSON-only responder. Generate varied correct answers across A, B, C, D. Never output anything except clean JSON array.",
                temperature=0.15,
                max_output_tokens=4500,
                top_p=0.9,
            ),
        )

        content = response.text.strip()

        # Clean the response - remove markdown code blocks if present
        if content.startswith("```"):
            # Extract content between code blocks
            parts = content.split("```")
            content = parts[1] if len(parts) > 1 else content
            # Remove 'json' if it's right after the opening ```
            if content.startswith("json"):
                content = content[4:].strip()

        # Find JSON array boundaries
        start_idx = content.find("[")
        end_idx = content.rfind("]")

        if start_idx == -1 or end_idx == -1 or end_idx <= start_idx:
            return None, f"Could not find valid JSON array in response. Got: {content[:200]}..."

        content = content[start_idx:end_idx + 1].strip()

        # Parse JSON
        try:
            quiz_data = json.loads(content)
        except json.JSONDecodeError as e:
            return None, f"JSON parse error: {str(e)}\nContent: {content[:300]}..."

        # Validate structure
        if not isinstance(quiz_data, list):
            return None, "Response was not a JSON list."

        if len(quiz_data) == 0:
            return None, "Response contains empty list."

        # Trim excess or check for minimum
        if len(quiz_data) > num_questions:
            quiz_data = quiz_data[:num_questions]
        elif len(quiz_data) < num_questions:
            return None, f"Model returned only {len(quiz_data)} questions instead of {num_questions}. Try again or use shorter PDF."

        # Validate each question
        for idx, q in enumerate(quiz_data):
            if not isinstance(q, dict):
                return None, f"Question {idx} is not a dictionary."

            required_keys = ["question", "options", "correct"]
            for key in required_keys:
                if key not in q:
                    return None, f"Question {idx} missing '{key}' field."

            # Validate options
            if not isinstance(q["options"], list) or len(q["options"]) != 4:
                return None, f"Question {idx} must have exactly 4 options."

            # Validate correct answer
            if not isinstance(q["correct"], str) or q["correct"] not in ["A", "B", "C", "D"]:
                return None, f"Question {idx} has invalid correct answer: {q['correct']}"

            # Ensure question text is a string
            if not isinstance(q["question"], str):
                return None, f"Question {idx} text must be a string."

        # Post-processing: Fix if all answers are the same letter
        correct_answers = [q["correct"] for q in quiz_data]
        unique_answers = set(correct_answers)
        
        if len(unique_answers) < 3:
            # Too few unique answers — redistribute by swapping options so the
            # correct answer actually lands at the new position.
            distribution = ["A", "B", "C", "D"]
            letter_to_idx = {"A": 0, "B": 1, "C": 2, "D": 3}
            for idx, q in enumerate(quiz_data):
                old_correct = q["correct"]
                new_correct = distribution[idx % 4]
                if old_correct != new_correct:
                    old_pos = letter_to_idx[old_correct]
                    new_pos = letter_to_idx[new_correct]
                    q["options"][old_pos], q["options"][new_pos] = (
                        q["options"][new_pos], q["options"][old_pos]
                    )
                    q["correct"] = new_correct

        return quiz_data, None

    except Exception as e:
        error_msg = str(e)
        if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg or "quota" in error_msg.lower():
            return None, "Gemini API quota exceeded for today. Please try again tomorrow, or use a different API key with billing enabled."
        if "rate limit" in error_msg.lower():
            return None, "Rate limit hit — wait a minute and try again."
        return None, f"Error generating quiz: {error_msg}"
def pdf_quiz_view(request):
    teacher_id = request.session.get('teacher_id')
    if not teacher_id:
        return redirect('teacherlogin')

    COURSE_CHOICES = [
        'BSC IT','BSC CS','BCA','BSC AI','BSC MATHS',
        'BSC CHEMISTRY','BSC PHYSICS','BBA','BSC PYSCHOLOGY',
        'BSC GEOLOGY','BA GRAPHICS','BA MALAYALAM',
    ]

    context = {
        'quiz': None,
        'error': None,
        'filename': None,
        'course_choices': COURSE_CHOICES,
        'sem_choices': range(1, 9),
        'published': False,
    }

    if request.method == 'POST':
        # ── Publish a previously generated quiz ──────────────────────────
        if request.POST.get('action') == 'publish':
            import json as _json
            quiz_json = request.POST.get('quiz_json', '')
            title = request.POST.get('title', '').strip()
            course = request.POST.get('course', '')
            semester = request.POST.get('semester', '')
            filename = request.POST.get('source_filename', '')
            if not title or not course or not semester or not quiz_json:
                context['error'] = "Please fill in all fields before publishing."
            else:
                try:
                    teacher = teacher_register.objects.get(teacher_id=teacher_id)
                    quiz_data = _json.loads(quiz_json)
                    quiz_obj = models.Quiz.objects.create(
                        title=title, teacher=teacher,
                        course=course, semester=int(semester),
                        source_filename=filename,
                    )
                    for q in quiz_data:
                        opts = q.get('options', ['', '', '', ''])
                        models.QuizQuestion.objects.create(
                            quiz=quiz_obj,
                            question_text=q.get('question', ''),
                            option_a=opts[0] if len(opts) > 0 else '',
                            option_b=opts[1] if len(opts) > 1 else '',
                            option_c=opts[2] if len(opts) > 2 else '',
                            option_d=opts[3] if len(opts) > 3 else '',
                            correct_answer=q.get('correct', 'A'),
                        )
                    context['published'] = True
                    context['published_id'] = quiz_obj.id
                except Exception as pub_err:
                    context['error'] = f"Could not save quiz: {pub_err}"
            return render(request, 'pdf_quiz.html', context)

        # ── Generate quiz from PDF ────────────────────────────────────────
        if request.FILES.get('pdf_file'):
            pdf_file = request.FILES['pdf_file']
            if not pdf_file.name.lower().endswith('.pdf'):
                context['error'] = "Please upload a .pdf file."
            elif pdf_file.size > 15 * 1024 * 1024:
                context['error'] = "File too large (max ~15 MB)."
            else:
                context['filename'] = pdf_file.name
                text = extract_text_from_pdf(pdf_file)
                if text.startswith("[PDF extraction error"):
                    context['error'] = text
                else:
                    quiz, err = generate_quiz(text)
                    if err:
                        context['error'] = err
                    else:
                        import json as _json
                        context['quiz'] = quiz
                        context['quiz_json'] = _json.dumps(quiz)

    return render(request, 'pdf_quiz.html', context)


def teacher_quiz_attempts(request, quiz_id):
    teacher_id = request.session.get('teacher_id')
    if not teacher_id:
        return redirect('teacherlogin')
    quiz = get_object_or_404(models.Quiz, id=quiz_id, teacher__teacher_id=teacher_id)
    attempts = models.QuizAttempt.objects.filter(quiz=quiz).select_related('student').order_by('-attempted_at')
    return render(request, 'teacher_quiz_attempts.html', {'quiz': quiz, 'attempts': attempts})


def teacher_my_quizzes(request):
    teacher_id = request.session.get('teacher_id')
    if not teacher_id:
        return redirect('teacherlogin')
    teacher = get_object_or_404(teacher_register, teacher_id=teacher_id)
    quizzes = models.Quiz.objects.filter(teacher=teacher).order_by('-created_at')
    return render(request, 'teacher_my_quizzes.html', {'quizzes': quizzes})


def student_quizzes(request):
    if not request.session.get('student_id'):
        return redirect('studentlogin')
    student = get_object_or_404(student_register, student_id=request.session['student_id'])
    available = models.Quiz.objects.filter(course=student.course, semester=student.semester).order_by('-created_at')
    attempted_ids = set(models.QuizAttempt.objects.filter(student=student).values_list('quiz_id', flat=True))
    quiz_list = [{'quiz': q, 'attempted': q.id in attempted_ids} for q in available]
    return render(request, 'student_quizzes.html', {'student': student, 'quiz_list': quiz_list})


def student_take_quiz(request, quiz_id):
    if not request.session.get('student_id'):
        return redirect('studentlogin')
    student = get_object_or_404(student_register, student_id=request.session['student_id'])
    quiz = get_object_or_404(models.Quiz, id=quiz_id, course=student.course, semester=student.semester)

    already_attempted = models.QuizAttempt.objects.filter(quiz=quiz, student=student).exists()
    if already_attempted:
        return redirect('quiz_result', quiz_id=quiz_id)

    questions = list(quiz.questions.all())

    if request.method == 'POST':
        score = 0
        for q in questions:
            answered = request.POST.get(f'q_{q.id}', '')
            if answered.upper() == q.correct_answer.upper():
                score += 1
        models.QuizAttempt.objects.create(
            quiz=quiz, student=student,
            score=score, total_questions=len(questions),
        )
        return redirect('quiz_result', quiz_id=quiz_id)

    return render(request, 'take_quiz.html', {'quiz': quiz, 'questions': questions})


def student_quiz_result(request, quiz_id):
    if not request.session.get('student_id'):
        return redirect('studentlogin')
    student = get_object_or_404(student_register, student_id=request.session['student_id'])
    quiz = get_object_or_404(models.Quiz, id=quiz_id)
    attempt = get_object_or_404(models.QuizAttempt, quiz=quiz, student=student)
    percent = round((attempt.score / attempt.total_questions) * 100) if attempt.total_questions else 0
    return render(request, 'quiz_result.html', {'quiz': quiz, 'attempt': attempt, 'percent': percent})

def add_student_marks(request):
    teacher_id = request.session.get('teacher_id')
    try:
        teacher = teacher_register.objects.get(teacher_id=teacher_id)
    except teacher_register.DoesNotExist:
        return render(request, 'error.html', {'message': 'Teacher not found'})

    # Get courses and semesters taught by this teacher
    timetables = Timetable.objects.filter(faculty=teacher).distinct()
    courses = timetables.values_list('course', flat=True).distinct()
    semesters = timetables.values_list('semester', flat=True).distinct()

    if request.method == "POST":
        student_id = request.POST.get('student_id')
        marks_type = request.POST.get('type')
        marks_obtained = request.POST.get('marks_obtained')

        try:
            student = student_register.objects.get(id=student_id)
            models.StudentMarks.objects.create(
                student=student,
                type=marks_type,
                marks_obtained=float(marks_obtained)
            )
            messages.success(request, f'Marks added successfully for {student.name}!')
            return redirect('marks_list')
        except student_register.DoesNotExist:
            messages.error(request, 'Student not found!')
        except ValueError:
            messages.error(request, 'Invalid marks value!')

    return render(request, 'add_student_marks.html', {
        'teacher': teacher,
        'courses': courses,
        'semesters': semesters,
    })

from django.http import JsonResponse
from .models import student_register

from django.http import JsonResponse

def get_students_by_course(request):

    course = request.GET.get("course")
    semester = request.GET.get("semester")

    students = student_register.objects.filter(
        course=course,
        semester=semester
    ).values("id", "name", "student_id")

    return JsonResponse(list(students), safe=False)

def marks_list(request):
    """Display all student marks"""
    marks = models.StudentMarks.objects.select_related('student').order_by('-date_recorded')
    
    # Optional: Filter by teacher's students
    teacher_id = request.session.get('teacher_id')
    if teacher_id:
        try:
            teacher = teacher_register.objects.get(teacher_id=teacher_id)
            timetables = Timetable.objects.filter(faculty=teacher)
            if timetables.exists():
                course_semester_list = timetables.values_list('course', 'semester').distinct()
                q_filter = Q()
                for cs in course_semester_list:
                    q_filter |= Q(student__course=cs[0], student__semester=cs[1])
                marks = marks.filter(q_filter) if q_filter else marks.none()
        except:
            pass
    
    return render(request, 'marks_list.html', {'marks': marks})
from .models import StudentMarks
def edit_student_marks(request, marks_id):
    """Edit student marks"""
    try:
        mark = StudentMarks.objects.get(id=marks_id)
    except StudentMarks.DoesNotExist:
        messages.error(request, 'Marks record not found!')
        return redirect('marks_list')

    if request.method == "POST":
        mark.type = request.POST.get('type')
        mark.marks_obtained = float(request.POST.get('marks_obtained'))
        mark.save()
        messages.success(request, 'Marks updated successfully!')
        return redirect('marks_list')

    return render(request, 'edit_student_marks.html', {'mark': mark})

def delete_student_marks(request, marks_id):
    """Delete student marks"""
    try:
        mark = StudentMarks.objects.get(id=marks_id)
        student_name = mark.student.name
        mark.delete()
        messages.success(request, f'Marks deleted for {student_name}!')
    except StudentMarks.DoesNotExist:
        messages.error(request, 'Marks record not found!')
    
    return redirect('marks_list')

# yourapp/views.py
from django.shortcuts import render, get_object_or_404
from django.db.models import Sum, Avg, Count
from .models import StudentMarks, student_register   # ← your student model

def student_marks_list(request):
    # Get all students who have at least one mark entry
    students = student_register.objects.filter(
        studentmarks__isnull=False
    ).distinct()

    # Annotate useful summary stats
    students = students.annotate(
        total_marks=Sum('studentmarks__marks_obtained'),
        average_marks=Avg('studentmarks__marks_obtained'),
        marks_count=Count('studentmarks'),
        last_recorded=Max('studentmarks__date_recorded')
    ).order_by('-total_marks')  # or '-average_marks' or 'student_name'

    context = {
        'students': students,
    }
    return render(request, 'marks/student_marks_list.html', context)


def student_marks_detail(request, student_id):
    student = get_object_or_404(student_register, id=student_id)

    marks_entries = StudentMarks.objects.filter(student=student).order_by('-date_recorded')

    # Summary stats for this student
    stats = marks_entries.aggregate(
        total=Sum('marks_obtained'),
        average=Avg('marks_obtained'),
        count=Count('id'),
        highest=Max('marks_obtained'),
        lowest=Min('marks_obtained')
    )

    context = {
        'student': student,
        'marks_entries': marks_entries,
        'stats': stats,
    }
    return render(request, 'marks/student_marks_detail.html', context)


# Student Views for Marks and Assessment Results
def student_my_marks(request):
    """Display student's marks"""
    try:
        if 'student_id' not in request.session:
            return redirect('studentlogin')
        
        student = student_register.objects.get(student_id=request.session['student_id'])
    except student_register.DoesNotExist:
        return redirect('studentlogin')
    
    marks = StudentMarks.objects.filter(student=student).order_by('-date_recorded')
    
    # Calculate stats
    from django.db.models import Sum, Avg, Count, Max, Min
    stats = marks.aggregate(
        total=Sum('marks_obtained'),
        average=Avg('marks_obtained'),
        count=Count('id'),
        highest=Max('marks_obtained'),
        lowest=Min('marks_obtained')
    )
    
    context = {
        'student': student,
        'marks': marks,
        'stats': stats,
    }
    return render(request, 'student_my_marks.html', context)


def student_my_assessments(request):
    """Display student's assessment results"""
    try:
        if 'student_id' not in request.session:
            return redirect('studentlogin')
        
        student = student_register.objects.get(student_id=request.session['student_id'])
    except student_register.DoesNotExist:
        return redirect('studentlogin')
    
    assessments = models.AssessmentResult.objects.filter(student=student).order_by('-date_recorded')
    
    # Calculate percentage for each assessment
    assessments_with_percentage = []
    for assessment in assessments:
        if assessment.out_of_marks > 0:
            percentage = (assessment.marks_obtained / assessment.out_of_marks) * 100
        else:
            percentage = 0
        assessments_with_percentage.append({
            'id': assessment.id,
            'assessment': assessment.assessment,
            'marks_obtained': assessment.marks_obtained,
            'out_of_marks': assessment.out_of_marks,
            'percentage': round(percentage, 1),
            'feedback': assessment.feedback,
            'date_recorded': assessment.date_recorded,
        })
    
    # Calculate stats
    from django.db.models import Sum, Avg, Count, Max, Min
    stats = assessments.aggregate(
        total=Sum('marks_obtained'),
        average=Avg('marks_obtained'),
        count=Count('id'),
        highest=Max('marks_obtained'),
        lowest=Min('marks_obtained')
    )
    
    context = {
        'student': student,
        'assessments': assessments_with_percentage,
        'stats': stats,
    }
    return render(request, 'student_my_assessments.html', context)


def view_alerts(request):
    """Display alerts for the logged-in teacher's own students only."""
    try:
        if 'teacher_id' not in request.session:
            return redirect('teacherlogin')
        teacher = teacher_register.objects.get(teacher_id=request.session['teacher_id'])
    except teacher_register.DoesNotExist:
        return redirect('teacherlogin')

    timetables = Timetable.objects.filter(faculty=teacher)
    if timetables.exists():
        q = Q()
        for tt in timetables:
            q |= Q(student__course=tt.course, student__semester=tt.semester)
        alerts = models.Alerts.objects.filter(q).order_by('-created_at')
    else:
        alerts = models.Alerts.objects.none()

    context = {
        'teacher': teacher,
        'alerts': alerts,
        'total_alerts': alerts.count(),
    }
    return render(request, 'view_alerts.html', context)

def admin_profile(request):
    adminusername = request.session.get('adminusername')

    if not adminusername:
        return redirect('adminlogin')

    context = {
        "adminusername": adminusername,
        "email": "admin@eduvision.com",
        "role": "System Administrator",
        "contact": "+91 9876543210"
    }

    return render(request, "admin_profile.html", context)


def batch_promote(request):
    if 'adminusername' not in request.session:
        return redirect('adminlogin')

    COURSE_CHOICES = [
        'BSC IT', 'BSC CS', 'BCA', 'BSC AI', 'BSC MATHS',
        'BSC CHEMISTRY', 'BSC PHYSICS', 'BBA', 'BSC PYSCHOLOGY',
        'BSC GEOLOGY', 'BA GRAPHICS', 'BA MALAYALAM',
    ]
    SEM_CHOICES = list(range(1, 9))

    context = {
        'courses': COURSE_CHOICES,
        'sems': SEM_CHOICES,
    }

    if request.method == 'POST':
        step = request.POST.get('step')
        course = request.POST.get('course', '').strip()
        semester_raw = request.POST.get('semester', '')

        if not course or not semester_raw:
            context['error'] = 'Please select both a course and a semester.'
            return render(request, 'batch_promote.html', context)

        try:
            semester = int(semester_raw)
        except ValueError:
            context['error'] = 'Invalid semester value.'
            return render(request, 'batch_promote.html', context)

        is_graduation = (semester == 8)
        next_semester = None if is_graduation else semester + 1

        if step == 'preview':
            students = (
                student_register.objects
                .filter(course=course, semester=semester, is_graduated=False)
                .order_by('name')
            )
            context.update({
                'step': 'preview',
                'students': students,
                'student_count': students.count(),
                'course': course,
                'semester': semester,
                'next_semester': next_semester,
                'is_graduation': is_graduation,
            })
            return render(request, 'batch_promote.html', context)

        elif step == 'confirm':
            if is_graduation:
                count = (
                    student_register.objects
                    .filter(course=course, semester=semester, is_graduated=False)
                    .update(is_graduated=True)
                )
            else:
                count = (
                    student_register.objects
                    .filter(course=course, semester=semester, is_graduated=False)
                    .update(semester=semester + 1)
                )
            context.update({
                'step': 'done',
                'promoted': count,
                'course': course,
                'semester': semester,
                'next_semester': next_semester,
                'is_graduation': is_graduation,
            })
            return render(request, 'batch_promote.html', context)

    return render(request, 'batch_promote.html', context)

