from django.shortcuts import render, redirect
from users.models import User
from .models import AttendanceRule, Semester, AttendanceSummary, SuspiciousAttendance, AttendanceRecord
from .resource import AttendanceSummaryResource, SuspiciousAttendanceResource
from django.http import HttpResponse
from tablib import Dataset
from .forms import AttendanceRuleForm, SemesterForm
import tablib
from users.resources import StudentResource
from django.contrib import messages
from django.utils import timezone




def student_list(request):
    students = User.objects.filter(user_type='student')
    return render(request, "attendance/students.html", {"student_lists": students})


def import_students(request):
    if request.method == "POST" and request.FILES.get("file"):
        file = request.FILES["file"]
        
        try:
            dataset = tablib.Dataset()
            imported_data = dataset.load(file.read(), format="xlsx")
            
            # Create resource
            student_resource = StudentResource()
            
            # Dry run check
            result = student_resource.import_data(imported_data, dry_run=True)
            
            if result.has_errors():
                error_messages = []
                for row_errors in result.row_errors():
                    row_num, errors = row_errors
                    for error in errors:
                        error_messages.append(f"Row {row_num}: {error.error}")
                
                messages.error(request, f"Có lỗi khi import: {'; '.join(error_messages)}")
                return redirect("attendance:student_list")
            
            # Preview data if no errors
            preview = []
            for row in imported_data.dict:
                student_id = row.get("student_id")
                exists = User.objects.filter(student_id=student_id).exists()
                row["status"] = "Đã tồn tại" if exists else "Sẽ thêm mới"
                preview.append(row)
            
            request.session["imported_data"] = imported_data.dict
            return render(request, "attendance/students_preview.html", {"preview": preview})
            
        except Exception as e:
            messages.error(request, f"Lỗi khi đọc file: {str(e)}")
            return redirect("attendance:student_list")
    
    return redirect("attendance:student_list")

def confirm_import(request):
    """
    Người dùng bấm xác nhận import sau khi xem preview
    """
    imported_data = request.session.get("imported_data")
    if not imported_data:
        messages.error(request, "Không có dữ liệu để import.")
        return redirect("student_list")
    
    try:
        dataset = tablib.Dataset()
        dataset.dict = imported_data
        
        student_resource = StudentResource()
        result = student_resource.import_data(dataset, dry_run=False)
        
        # Clear session data
        del request.session["imported_data"]
        
        if result.has_errors():
            messages.error(request, "Có lỗi xảy ra trong quá trình import.")
        else:
            messages.success(request, f"Import thành công {result.total_rows} sinh viên!")
        
    except Exception as e:
        messages.error(request, f"Lỗi khi import: {str(e)}")
    
    return redirect("attendance:student_list")


def attendance_page(request):
    return render(request, "attendance/attendance_page.html")

def attendance_summary_page(request):
    # Lấy danh sách tất cả semester
    semesters = Semester.objects.all().order_by("-start_date")

    # Lấy semester được chọn (từ GET param), mặc định lấy từ AttendanceRule
    selected_semester_id = request.GET.get("semester_id")  # ✅ đổi thành semester_id
    if selected_semester_id:
        try:
            selected_semester = Semester.objects.get(id=selected_semester_id)
        except Semester.DoesNotExist:
            selected_semester = None
    else:
        rule = AttendanceRule.objects.first()
        selected_semester = rule.semester if rule and rule.semester else semesters.first()

    # Query summary theo semester được chọn
    summaries = AttendanceSummary.objects.filter(semester=selected_semester) if selected_semester else []

    context = {
        "semesters": semesters,
        "selected_semester": selected_semester,
        "attendane_summary_list": summaries,
    }
    return render(request, "attendance/attendance_summary_page.html", context)

def export_attendance_summary(request, semester_id=None):
    resource = AttendanceSummaryResource()

    if semester_id:
        queryset = AttendanceSummary.objects.filter(semester_id=semester_id)
    else:
        queryset = AttendanceSummary.objects.all()

    dataset: Dataset = resource.export(queryset)

    response = HttpResponse(
        dataset.export("xlsx"),   # ✅ dùng export("xlsx")
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["Content-Disposition"] = f'attachment; filename="attendance_summary.xlsx"'
    return response

def suspicious_attendance_page(request):
    queryset = SuspiciousAttendance.objects.all()
    context = {
        "suspicious_attendance_list": queryset
    }
    return render(request, "attendance/suspicious_attendance_page.html", context)

def export_suspicious_attendance_summary(request):
    resource = SuspiciousAttendanceResource()
    dataset: Dataset = resource.export()

    response = HttpResponse(
        dataset.export("xlsx"),   # ✅ dùng export("xlsx")
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["Content-Disposition"] = f'attachment; filename="suspicious_attendance.xlsx"'
    return response


def attendance_rule_page(request):
    rule, created = AttendanceRule.objects.get_or_create(pk=1)

    if request.method == "POST":
        if "save_rule" in request.POST:  # submit từ form rule
            form = AttendanceRuleForm(request.POST, instance=rule)
            semester_form = SemesterForm()
            if form.is_valid():
                form.save()
                return redirect("attendance:attendance_rule_page")

        elif "create_semester" in request.POST:  # submit từ form semester
            semester_form = SemesterForm(request.POST)
            form = AttendanceRuleForm(instance=rule)
            if semester_form.is_valid():
                semester_form.save()
                return redirect("attendance:attendance_rule_page")
    else:
        form = AttendanceRuleForm(instance=rule)
        semester_form = SemesterForm()

    return render(
        request,
        "attendance/attendance_rule_page.html",
        {"form": form, "semester_form": semester_form},
    )


def student_dashboard(request):
    student = request.user
    today = timezone.now().date()

    current_rule = AttendanceRule.objects.select_related("semester").first()
    current_semester = current_rule.semester if current_rule else None

    attendance_summary = None
    attendance_hours = 0
    if current_semester:
        attendance_summary = AttendanceSummary.objects.filter(
            student=student,
            semester=current_semester
        ).first()
        if attendance_summary:
            attendance_hours = round(attendance_summary.total_minutes / 60, 2)

    suspicious_records = SuspiciousAttendance.objects.filter(
        student=student
    ).order_by('-detected_at')

    attendance_records = []
    if current_semester:
        attendance_records = AttendanceRecord.objects.filter(
            student=student,
            checkin_time__date__gte=current_semester.start_date,
            checkin_time__date__lte=current_semester.end_date
        ).order_by('-checkin_time')

    context = {
        'current_semester': current_semester,
        'attendance_summary': attendance_summary,
        'attendance_hours': attendance_hours,
        'attendance_records': attendance_records,
        'suspicious_records': suspicious_records,
    }
    return render(request, 'attendance/student_dashboard.html', context)