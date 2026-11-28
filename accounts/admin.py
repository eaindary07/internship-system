from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser


class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Extra info', {'fields': ('student_id', 'faculty')}),
    )
    list_display = ('username', 'email', 'student_id', 'faculty', 'is_staff')


admin.site.register(CustomUser, CustomUserAdmin)