
from django.contrib import admin
from .models import Student, Course


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "duration", "fee")
    search_fields = ("name",)


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "email", "age", "phone", "course")
    search_fields = ("name", "email")
    list_filter = ("course",)

