from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import datetime


class Semester(models.Model):
    """
    Quản lý học kỳ (ví dụ: 01/01/2025 – 01/05/2025)
    """
    name = models.CharField(max_length=100)  # Ví dụ: "Học kỳ 1 - 2025"
    start_date = models.DateField()
    end_date = models.DateField()

    def __str__(self):
        return f"{self.name} ({self.start_date} → {self.end_date})"


class AttendanceRule(models.Model):
    semester = models.ForeignKey(
        Semester,
        on_delete=models.CASCADE,
        related_name="rules",
        help_text="Học kỳ mà quy định này áp dụng",
        null=True,  # cho phép null để tránh lỗi khi chưa có Semester
        blank=True,
    )
    start_time = models.TimeField()
    end_time = models.TimeField()

    def __str__(self):
        return f"{self.semester.name if self.semester else 'Chưa gán học kỳ'}: {self.start_time} → {self.end_time}"

class AttendanceRecord(models.Model):
    """
    Lưu sự kiện checkin / checkout của sinh viên
    """
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        limit_choices_to={'user_type': 'student'}
    )
    checkin_time = models.DateTimeField(default=timezone.now)
    checkout_time = models.DateTimeField(null=True, blank=True)

    # Lưu trực tiếp số phút ở lại
    duration_minutes = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.student.username} ({self.checkin_time} → {self.checkout_time})"

    def calculate_duration(self):
        """
        Tính số phút sinh viên ở lại trong khung giờ quy định.
        Logic đơn giản: chỉ tính thời gian nằm trong khung start_time -> end_time
        """
        if not self.checkout_time:
            return 0


        rule = AttendanceRule.objects.first()

        # Lấy time (bỏ date)
        checkin_time = self.checkin_time.time()
        checkout_time = self.checkout_time.time()
        rule_start = rule.start_time
        rule_end = rule.end_time

        # Debug: check ngoài rule
        if checkin_time < rule_start:
            return 999
        if checkout_time > rule_end:
            return 999

        # Tìm thời gian thực tế trong khung
        actual_start_time = max(checkin_time, rule_start)
        actual_end_time = min(checkout_time, rule_end)

        if actual_end_time <= actual_start_time:
            return 0

        from datetime import datetime, date
        today = date.today()
        start_dt = datetime.combine(today, actual_start_time)
        end_dt = datetime.combine(today, actual_end_time)

        duration_seconds = (end_dt - start_dt).total_seconds()
        return max(0, duration_seconds // 60)

class SuspiciousAttendance(models.Model):
    """
    Lưu các event check-in nhưng không checkout (gian lận hoặc bất thường)
    """
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        limit_choices_to={'user_type': 'student'}
    )
    checkin_time = models.DateTimeField()
    detected_at = models.DateTimeField(auto_now_add=True)  # thời điểm hệ thống phát hiện gian lận
    reason = models.CharField(max_length=255, default="Không checkout")  # mô tả lý do

    def __str__(self):
        return f"[Suspicious] {self.student.username} tại {self.checkin_time} ({self.reason})"

class AttendanceSummary(models.Model):
    """
    Tổng kết số giờ tích lũy của sinh viên trong từng học kỳ
    """
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        limit_choices_to={'user_type': 'student'}
    )
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE)
    total_minutes = models.PositiveIntegerField(default=0)  # lưu bằng phút để tính chính xác

    class Meta:
        unique_together = ('student', 'semester')

    def __str__(self):
        return f"{self.student.username} - {self.semester.name}: {self.total_minutes/60:.2f} giờ"


