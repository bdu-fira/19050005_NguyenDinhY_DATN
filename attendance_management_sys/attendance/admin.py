from django.contrib import admin
from .models import *

# Register your models here.
admin.site.register(Semester)
admin.site.register(AttendanceRule)
admin.site.register(SuspiciousAttendance)
admin.site.register(AttendanceSummary)

@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "student",
        "checkin_time",
        "checkout_time",
        "duration_minutes",
    )
    list_filter = ("checkin_time", "checkout_time")
    search_fields = ("student__username", "student__student_id")
