from django.db import models
from django.contrib.auth.models import User

class Teacher(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    # other fields
    def __str__(self):
        return self.user.get_full_name() or self.user.username

class Student(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(blank=False, null=False)
    roll_number = models.IntegerField() 
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.roll_number} - {self.name}"

class Attendance(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    date = models.DateField()
    status = models.CharField(max_length=10)

    def __str__(self):
        return f"{self.student.name} - {self.date}"