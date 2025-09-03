from django.urls import path

from .views import import_students, student_list, attendance_page, attendance_summary_page, export_attendance_summary, attendance_rule_page, confirm_import
from .views import suspicious_attendance_page, export_suspicious_attendance_summary, student_dashboard

app_name = "attendance"

urlpatterns = [
    
    path("students/", student_list, name="student_list"),
    path("import-students/", import_students, name="import_students"),
    path("confirm-import/", confirm_import, name="confirm_import"),
    
    path('attendance/', attendance_page, name='attendance'),
    
    path('attendance-summary/', attendance_summary_page),
    path("export-attendance-summary/<int:semester_id>/", export_attendance_summary, name="export_attendance_summary"),
    
    path("attendance-rule/", attendance_rule_page, name="attendance_rule_page"),
    
    path("suspicious/", suspicious_attendance_page, name="suspicious"),
    path("export-suspicious/", export_suspicious_attendance_summary, name="export_suspicious"),
    
    path("student-dashboard/", student_dashboard, name="student_dashboard"),
]