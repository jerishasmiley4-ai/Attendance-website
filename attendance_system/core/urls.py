from django.urls import path
from . import views

urlpatterns = [
    
    # core/urls.py

   path('login/', views.login_view, name='admin_login'),        # Admin login
   path('teacher/login/', views.teacher_login, name='teacher_login'),  # Teacher login
   path('logout/', views.logout_view, name='logout'),
    
    # Admin URLs
    path('', views.dashboard, name='dashboard'),  # Admin dashboard
    path('students/', views.students, name='students'),
    path('teachers/', views.teachers, name='teachers'),
    path('attendance/', views.attendance, name='attendance'),
    path('reports/', views.reports, name='reports'),
    path('export/', views.export_excel, name='export_excel'),
    # Teacher URLs
    path('teacher/dashboard/', views.teacher_dashboard, name='teacher_dashboard'),
    path('teacher/students/', views.teacher_students, name='teacher_students'),
    path('teacher/attendance/', views.teacher_attendance, name='teacher_attendance'),
    path('teacher/reports/', views.teacher_reports, name='teacher_reports'),
    path('teachers/delete/<int:id>/', views.delete_teacher, name='delete_teacher'),
    path('students/delete/<int:id>/', views.delete_student, name='delete_student'),
    path('students/edit/<int:id>/', views.edit_student, name='edit_student'),
    path('teachers/edit/<int:id>/', views.edit_teacher, name='edit_teacher'),
    path('students/add/', views.add_student, name='add_student'),
    path('teachers/add/', views.add_teacher, name='add_teacher'),
    
]