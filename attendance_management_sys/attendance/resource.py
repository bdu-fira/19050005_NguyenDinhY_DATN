from import_export import resources
from import_export import fields
from import_export.widgets import ForeignKeyWidget
from users.models import User
from django.conf import settings
from .models import AttendanceSummary, SuspiciousAttendance



class AttendanceSummaryResource(resources.ModelResource):
    student = fields.Field(
        column_name = 'student',
        attribute = 'student',
        widget=ForeignKeyWidget(settings.AUTH_USER_MODEL, field='student_id')
    )
    class Meta:
        model = AttendanceSummary
        fields = ('student', 'total_minutes')

class SuspiciousAttendanceResource(resources.ModelResource):
    student = fields.Field(
        column_name = 'student',
        attribute = 'student',
        widget=ForeignKeyWidget(settings.AUTH_USER_MODEL, field='student_id')
    )
    class Meta:
        model = SuspiciousAttendance
        fields = ('student', 'checkin_time', 'detected_at', 'reason')

