from django.urls import path # type: ignore
from . import views



urlpatterns = [
    path('',views.index,name='index'),
    path('studentreg/',views.studentreg,name='studentreg'),
    path('teacherreg/',views.teacherreg,name='teacherreg'),
    path('studentlogin/',views.studentlogin,name='studentlogin'),
    path('teacherlogin/',views.teacherlogin,name='teacherlogin'),
    path('forgot-password/<str:user_type>/', views.forgot_password, name='forgot_password'),
    path('studenthome/',views.studenthome,name='studenthome'),
    path('teacherhome/',views.teacherhome,name='teacherhome'),
    path('teacher_profile/',views.teacher_profile,name='teacher_profile'),
    path('teacheredit/',views.teacher_editprofile,name='teacheredit'),
    path('edituser_profile/',views.edituser_profile,name='edituser_profile'),
    path('profile/',views.profile,name='profile'),
    path('logout/',views.logout,name='logout'),
    path('adminlogin/',views.adminlogin,name='adminlogin'),
    path('adminhome/',views.adminhome,name='adminhome'),
    path('userlist/',views.userlist,name='userlist'),
    path('get-students/', views.get_students, name='get_students'),

    path('delete_user/<int:id>/',views.delete_user,name='delete_user'),
    path('teacherlist/',views.teacherlist,name='teacherlist'),
    path('delete_teacher/<int:id>/',views.delete_teacher,name='delete_teacher'),
    path('approveteacher/<int:id>/',views.approveteacher,name='approveteacher'),
    path('rejectteacher/<int:id>/',views.rejectteacher,name='rejectteacher'),
    path('add_timetable/<int:teacher_id>/', views.add_timetable, name='add_timetable'),
    path('timetablelist/', views.timetablelist, name='timetablelist'),
    path('edit_timetable/<int:timetable_id>/', views.edit_timetable, name='edit_timetable'),
    path('delete_timetable/<int:timetable_id>/', views.delete_timetable, name='delete_timetable'),
    path('teachertimetable/<int:teacher_id>/', views.teachertimetable, name='teachertimetable'),
    path('my-materials/', views.my_materials, name='my_materials'),
    path('upload_files/', views.upload_files, name='upload_files'),
    path('add_hours/<int:timetable_id>/', views.add_hours, name='add_hours'),
    # path('timetable_view/', views.timetable_view, name='timetable_view'),
    path('st_view_timetable/',views.student_timetable_view,name='st_view_timetable'),
    path('view_material/', views.materiallist, name='view_material'),
    path('view_material_teacher/', views.materiallistTeacher, name='view_material_teacher'),
    path('view_material_student/', views.materiallistStudent, name='view_material_student'),
    path('leave_apply/', views.apply_leave, name='leave_apply'),
    path('st_leavelist/', views.leavelist, name='st_leavelist'),
    path('leave_edit/<int:id>/', views.leave_edit, name='leave_edit'),
    path('leave_delete/<int:id>/', views.leave_delete, name='leave_delete'),
    path('teacher_leave_list/', views.teacher_leave_list, name='teacher_leave_list'),
    path('teacher_apply_leave/', views.teacher_apply_leave, name='teacher_apply_leave'),
    path('view_teacher_leaves/', views.view_teacher_leaves, name='view_teacher_leaves'),
    path('delete_teacher_leave/',views.delete_teacher_leave,name='delete_teacher_leave'),
    path('leave/approve/<int:leave_id>/', views.approve_leave, name='approve_leave'),
    path('leave/reject/<int:leave_id>/', views.reject_leave, name='reject_leave'),
    path('adminstdleavelist/', views.adminstdleavelist, name='adminstdleavelist'),
    path('delete_student_leave/<int:id>/', views.delete_student_leave, name='delete_student_leave'),
    # path('capture/', views.capture_page, name='capture'),
    # path('api/analyze/', views.analyze_frames, name='analyze'),
    # path('api/quick-analyze/', views.quick_analyze, name='quick_analyze'),
    path('complaint_form/', views.register_complaint, name='complaint_form'),
   path('view_complaints/', views.view_complaints, name='view_complaints'),

    path('read_complaints/<int:complaint_id>/', views.read_complaint, name='read_complaints'),



    path("my-attendance/", views.student_attendance_view, name="student_attendance"),

    path('attendance/', views.mark_attendance, name='attendance'),
    path('list_attendance/',views.list_attendance,name='list_attendance'),
    path('update_attendance/<int:attendance_id>/<str:status>/', views.update_attendance_status, name='update_attendance_status'),
    path('assessment_list/',views.assessment_list,name='assessment_list'),
    path('add-assessment/', views.add_assessment, name='add_assessment'),
    path('delete_a/<int:id>/',views.delete_a,name='delete_a'),
    path('std_assessments/',views.std_assessments,name='std_assessments'),
    path('mark-attendance/<int:timetable_hour_id>/', 
         views.mark_attendance_manual, 
         name='mark_attendance_manual'),
    path('mark-attendance/bulk/', 
         views.mark_attendance_bulk, 
         name='mark_attendance_bulk'),
     # Teacher's own leave list (view their submitted leaves)
    path('teacher-leave-list/', views.teacher_leave_list, name='teacher_leave_list'),

    # Apply for leave (form)


    # Admin/Principal view: list all pending teacher leaves
    path('teacher-leave-admin/', views.teacher_leave_admin_list, name='teacher_leave_admin_list'),

    # Approve/Reject a specific leave (admin/principal only)
    path('teacher-leave/approve/<int:leave_id>/', views.approve_teacher_leave, name='approve_teacher_leave'),
    path('teacher-leave/reject/<int:leave_id>/', views.reject_teacher_leave, name='reject_teacher_leave'),

    # Optional: Delete own leave (teacher only)
    path('teacher-leave/delete/<int:leave_id>/', views.delete_teacher_leave, name='delete_teacher_leave'),
    path('capture/', views.attention_capture_page, name='capture_page'),
    path('analyze_behavior/', views.analyze_behavior, name='analyze_api'),
    path('view_class/<str:course>/<str:semester>/', views.view_class_details, name='view_class_details'),
    path('pdf-quiz/', views.pdf_quiz_view, name='pdf_quiz'),
    path('add-lessonplan/', views.add_lessonplan, name='add_lessonplan'),
    path('lessonplan-list/', views.lessonplan_list, name='lessonplan_list'),
    path('add-student-marks/', views.add_student_marks, name='add_student_marks'),
    path('get-students-by-course/', views.get_students_by_course, name='get_students_by_course'),
    path('marks-list/', views.marks_list, name='marks_list'),
    path('edit-student-marks/<int:marks_id>/', views.edit_student_marks, name='edit_student_marks'),
    path('delete-student-marks/<int:marks_id>/', views.delete_student_marks, name='delete_student_marks'),
    path('update_hours/<int:timetable_id>/', views.update_hours, name='update_hours'),

    # Assessment results (teacher)
    path('add-assessment-result/', views.add_assessment_result, name='add_assessment_result'),
    path('get-students-by-assessment/', views.get_students_by_assessment, name='get_students_by_assessment'),
    path('assessment-result-list/', views.assessment_result_list, name='assessment_result_list'),
    path('edit-assessment-result/<int:result_id>/', views.edit_assessment_result, name='edit_assessment_result'),
    path('delete-assessment-result/<int:result_id>/', views.delete_assessment_result, name='delete_assessment_result'),
    path('students/marks/', views.student_marks_list, name='student_marks_list'),
    path('student/<int:student_id>/marks/', views.student_marks_detail, name='student_marks_detail'),
    
    # Student views for their marks and assessments
    path('my-marks/', views.student_my_marks, name='student_my_marks'),
    path('my-assessments/', views.student_my_assessments, name='student_my_assessments'),
    
    # Alerts
    path('view-alerts/', views.view_alerts, name='view_alerts'),
    path('admin_profile/', views.admin_profile, name='admin_profile'),
    path('batch-promote/', views.batch_promote, name='batch_promote'),

    # Quiz
    path('student/quizzes/', views.student_quizzes, name='student_quizzes'),
    path('teacher/quizzes/', views.teacher_my_quizzes, name='teacher_my_quizzes'),
    path('teacher/quiz/<int:quiz_id>/attempts/', views.teacher_quiz_attempts, name='teacher_quiz_attempts'),
    path('student/quiz/<int:quiz_id>/take/', views.student_take_quiz, name='take_quiz'),
    path('student/quiz/<int:quiz_id>/result/', views.student_quiz_result, name='quiz_result'),
]

    





    
