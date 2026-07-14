from django.contrib import admin # type: ignore
from . models import *

# Register your models here.
admin.site.register(student_register)
admin.site.register(teacher_register)
admin.site.register(Timetable)
admin.site.register(Student_Attendance)
admin.site.register(TimetableHour)

