"""Registers our models with Django's built-in admin site at /admin/."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Coordinator, Course, Mentor, Section, Spacetime, Student, User

admin.site.register(User, UserAdmin)


class SpacetimeInline(admin.TabularInline):
    model = Spacetime
    extra = 0


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    inlines = (SpacetimeInline,)
    list_display = ("id", "__str__", "capacity")


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "course", "section", "active")
    list_filter = ("active", "course")


admin.site.register([Course, Coordinator, Mentor])
