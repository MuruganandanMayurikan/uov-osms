from django.contrib import admin
from .models import Department, Office, StaffProfile, StatusLog, Notification, StudentProfile

@admin.register(StaffProfile)
class StaffProfileAdmin(admin.ModelAdmin):
    list_display = ('staff_id', 'user', 'department', 'office', 'role', 'status', 'status_updated_at')
    list_filter = ('role', 'status', 'department', 'office__department')
    search_fields = ('staff_id', 'user__username', 'user__first_name', 'user__email')
    list_editable = ('role',)

admin.site.register([Department, Office, StatusLog, Notification, StudentProfile])
