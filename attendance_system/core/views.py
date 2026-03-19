from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import authenticate, login, logout
from .models import Student, Teacher, Attendance
from datetime import date
from django.contrib import messages
from datetime import date 


# ADMIN VIEWS

@user_passes_test(lambda u: u.is_superuser)
def dashboard(request):
    student_count = Student.objects.count()
    teacher_count = Teacher.objects.count()
    today_attendance = Attendance.objects.filter(date=date.today()).count()
    context = {
        "student_count": student_count,
        "teacher_count": teacher_count,
        "today_attendance": today_attendance
    }
    return render(request, "dashboard.html", context)


from django.core.paginator import Paginator
from django.db.models import Q
from django.db.models.functions import Lower

@login_required(login_url='admin_login')
@user_passes_test(lambda u: u.is_superuser)
def students(request):

    teachers = Teacher.objects.all()


    query = request.GET.get('q')

    students_list = Student.objects.all().order_by(Lower('name'))
    teacher_id = request.GET.get('teacher')

    if teacher_id:
       students_list = students_list.filter(teacher_id=teacher_id)

    if query:
        students_list = students_list.filter(
            Q(name__icontains=query) |
            Q(email__icontains=query) |
            Q(roll_number__icontains=query)
        )

    paginator = Paginator(students_list, 5)
    page = request.GET.get('page')
    students = paginator.get_page(page)
    if request.method == "POST":
        name = request.POST.get("name")
        roll_number = request.POST.get("roll_number")
        email = request.POST.get("email")
        teacher_id = request.POST.get("teacher")

        teacher = Teacher.objects.get(id=teacher_id)

        Student.objects.create(
            name=name,
            roll_number=roll_number,
            email=email,
            teacher=teacher
        )

        messages.success(request, "Student added successfully ✅")
        return redirect('students')

    return render(request, "students.html", {
        "students": students,
        "teachers": teachers
    })

@login_required(login_url='admin_login')
@user_passes_test(lambda u: u.is_superuser)
def delete_student(request, id):
    student = Student.objects.get(id=id)
    student.delete()
    return redirect('students')

@login_required(login_url='admin_login')
@user_passes_test(lambda u: u.is_superuser)
def teachers(request):

    teachers = Teacher.objects.all()


    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        username = request.POST.get("username")
        password = request.POST.get("password")

        from django.contrib.auth.models import User


        user = User.objects.create_user(
            username=username,
            password=password,
            email=email   
        )

        Teacher.objects.create(
            user=user,
            name=name
        )
     
        return redirect('teachers')

    return render(request, "teachers.html", {"teachers": teachers})
@login_required(login_url='admin_login')
@user_passes_test(lambda u: u.is_superuser)
def delete_teacher(request, id):
    teacher = Teacher.objects.get(id=id)


    teacher.user.delete()
    teacher.delete()

    return redirect('teachers')

@login_required(login_url='admin_login')
@user_passes_test(lambda u: u.is_superuser)
def attendance(request):
    students = Student.objects.all().order_by('name')
    selected_date = request.GET.get('date')

    if selected_date:
        today = selected_date
    else:
        today = date.today()


    attendance_today = {}
    for student in students:
        record = Attendance.objects.filter(student=student, date=today).first()
        if record:
            attendance_today[student.id] = record.status

 
    already_marked = Attendance.objects.filter(date=today).exists()
    
    
    if request.method == "POST":
        for student in students:
            status = request.POST.get(f"status_{student.id}")

            if status:
                Attendance.objects.update_or_create(
                    student=student,
                    date=today,
                    defaults={"status": status}
                )

        return redirect('attendance')

   
    return render(request, "attendance.html", {
        "students": students,
        "attendance_today": attendance_today,
        "already_marked": already_marked,
        "today": today,
        "selected_date": selected_date,
        "is_admin": request.user.is_superuser
    })

@user_passes_test(lambda u: u.is_superuser)
def reports(request):
    students = Student.objects.all().order_by('name')
    reports = []
    total_working_days = Attendance.objects.values('date').distinct().count()
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    month = request.GET.get('month')
    for student in students:
        attendance_qs = Attendance.objects.filter(student=student)

        if start_date and end_date:
            attendance_qs = attendance_qs.filter(date__range=[start_date, end_date])

        if month:
            year, month_val = month.split('-')
            attendance_qs = attendance_qs.filter(date__year=year, date__month=month_val)

        total = attendance_qs.count()
        present = attendance_qs.filter(status="present").count()
        absent = total - present
        percentage = (present / total * 100) if total > 0 else 0

        reports.append({
            "student": student,
            "total_days": total,
            "present": present,
            "absent": absent,
            "percentage": percentage
        })
    return render(request, "reports.html", {
    "reports": reports,
    "total_working_days": total_working_days
})


# TEACHER VIEWS

def teacher_login(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            try:
                teacher = Teacher.objects.get(user=user)
                login(request, user)
                return redirect('teacher_dashboard')
            except Teacher.DoesNotExist:
                messages.error(request, "You are not a teacher!")
        else:
            messages.error(request, "Invalid username or password")
    return render(request, "login.html")


@login_required(login_url='teacher_login')
def teacher_dashboard(request):
    teacher = Teacher.objects.get(user=request.user)
    student_count = Student.objects.filter(teacher=teacher).count()
    today_attendance = Attendance.objects.filter(student__teacher=teacher, date=date.today()).count()
    context = {
        "student_count": student_count,
        "today_attendance": today_attendance
    }
    return render(request, "dashboard.html", context)


@login_required(login_url='teacher_login')
def teacher_students(request):
    teacher = Teacher.objects.get(user=request.user)
    students = Student.objects.filter(teacher=teacher).order_by('name')
    return render(request, "students.html", {"students": students})


@login_required(login_url='teacher_login')
def teacher_attendance(request):
    teacher = Teacher.objects.get(user=request.user)
    students = Student.objects.filter(teacher=teacher)
    selected_date = request.GET.get('date')

    if selected_date:
       today = selected_date
    else:
       today = date.today()

    attendance_today = {}
    for student in students:
        record = Attendance.objects.filter(student=student, date=today).first()
        if record:
            attendance_today[student.id] = record.status

    already_marked = Attendance.objects.filter(student__teacher=teacher, date=today).exists()

    if request.method == "POST" and not already_marked:
        for student in students:
            status = request.POST.get(f"status_{student.id}")

            if status:
                Attendance.objects.create(
                    student=student,
                    date=today,
                    status=status
                )

        return redirect('teacher_attendance')

    return render(request, "attendance.html", {
        "students": students,
        "attendance_today": attendance_today,
        "already_marked": already_marked,
        "today": today,
        "selected_date": selected_date
    })
    

@login_required(login_url='teacher_login')
def teacher_reports(request):
    teacher = Teacher.objects.get(user=request.user)
    students = Student.objects.filter(teacher=teacher).order_by('name')

    reports = []
    month = request.GET.get('month')

    for student in students:
        attendance_qs = Attendance.objects.filter(student=student)

        if month:
            year, month_val = month.split('-')
            attendance_qs = attendance_qs.filter(date__year=year, date__month=month_val)

        total = attendance_qs.count()
        present = attendance_qs.filter(status="present").count()
        absent = attendance_qs.filter(status="absent").count()

        percentage = round((present / total) * 100, 2) if total > 0 else 0

        reports.append({
            "student": student,
            "total_days": total,
            "present": present,
            "absent": absent,
            "percentage": percentage
        })

    return render(request, "reports.html", {"reports": reports})

def login_view(request):
    """Handles both admin and teacher login from the same page"""
    message = ""

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            # Redirect based on user type
            if user.is_superuser:
                return redirect('dashboard')       
            else:
                return redirect('teacher_dashboard') 
        else:
            error = "Invalid username or password"
            return render(request, 'login.html', {'error': error})
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('admin_login') 
import csv
from django.http import HttpResponse

def export_excel(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="attendance_report.csv"'

    writer = csv.writer(response)
    writer.writerow(['Student', 'Total Days', 'Present', 'Absent', 'Percentage'])

    students = Student.objects.all()

    for student in students:
        total = Attendance.objects.filter(student=student).count()
        present = Attendance.objects.filter(student=student, status="present").count()
        absent = total - present
        percentage = (present / total * 100) if total > 0 else 0

        writer.writerow([student.name, total, present, absent, round(percentage, 2)])

    return response

@login_required(login_url='admin_login')
@user_passes_test(lambda u: u.is_superuser)
def edit_student(request, id):
    student = Student.objects.get(id=id)
    teachers = Teacher.objects.all()

    if request.method == "POST":
        student.name = request.POST.get("name")
        student.roll_number = request.POST.get("roll_number")
        student.email = request.POST.get("email")  
        
        teacher_id = request.POST.get("teacher")
        student.teacher = Teacher.objects.get(id=teacher_id)
 
        student.save()
        messages.success(request, "Student updated successfully ✅")
        return redirect('students')

    return render(request, "edit_student.html", {
        "student": student,
        "teachers": teachers
    })

@login_required(login_url='admin_login')
@user_passes_test(lambda u: u.is_superuser)
def edit_teacher(request, id):
    teacher = Teacher.objects.get(id=id)

    if request.method == "POST":
        user = teacher.user
        user.first_name = request.POST.get("first_name")
        user.last_name = request.POST.get("last_name")
        user.email = request.POST.get("email")
        user.save()
        messages.success(request, "Teacher updated successfully ✅")
        return redirect('teachers')

    return render(request, "edit_teacher.html", {"teacher": teacher})

@login_required(login_url='admin_login')
@user_passes_test(lambda u: u.is_superuser)
def add_student(request):
    teachers = Teacher.objects.all()

    if request.method == "POST":
        name = request.POST.get("name")
        roll_number = request.POST.get("roll_number")
        email = request.POST.get("email")
        teacher_id = request.POST.get("teacher")

        teacher = Teacher.objects.get(id=teacher_id)

        Student.objects.create(
            name=name,
            roll_number=roll_number,
            email=email,
            teacher=teacher
        )

        messages.success(request, "Student added successfully ✅")
        return redirect('students')

    return render(request, "add_student.html", {"teachers": teachers})

@login_required(login_url='admin_login')
@user_passes_test(lambda u: u.is_superuser)
def add_teacher(request):
    if request.method == "POST":
        name = request.POST.get("name")
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")

        from django.contrib.auth.models import User

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        Teacher.objects.create(user=user, name=name)

        messages.success(request, "Teacher added successfully ✅")
        return redirect('teachers')

    return render(request, "add_teacher.html")
  