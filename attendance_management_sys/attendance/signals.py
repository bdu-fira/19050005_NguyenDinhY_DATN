# signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .models import AttendanceRecord, AttendanceRule, AttendanceSummary

@receiver(post_save, sender=AttendanceRecord)
def attendance_record_changed(sender, instance, created, **kwargs):
    channel_layer = get_channel_layer()
    data = {
        "student_code": instance.student.student_id,
        "checkin_time": instance.checkin_time.strftime("%Y-%m-%d %H:%M:%S"),
        "checkout_time": instance.checkout_time.strftime("%Y-%m-%d %H:%M:%S") if instance.checkout_time else None,
        "duration_minutes": instance.duration_minutes,
        "event": "checkin" if created else "checkout",
    }
    print(data["student_code"])
    async_to_sync(channel_layer.group_send)(
        "attendance_group",
        {
            "type": "attendance_event",
            "data": data
        }
    )


@receiver(post_save, sender=AttendanceRecord)
def update_summary(sender, instance, created, **kwargs):
    """
    Cập nhật AttendanceSummary sau khi AttendanceRecord được lưu.
    Chỉ cập nhật khi có checkout_time hợp lệ
    và checkin_time nằm trong khoảng thời gian của semester.
    """
    if not instance.checkout_time:
        return

    # Tính lại duration_minutes
    duration = instance.calculate_duration()
    if duration in (0, 999):  # 999 = invalid ngoài khung rule
        return

    # Tránh loop save vô hạn
    if instance.duration_minutes != duration:
        AttendanceRecord.objects.filter(pk=instance.pk).update(duration_minutes=duration)

    # ✅ Lấy semester trực tiếp từ AttendanceRule
    rule = AttendanceRule.objects.first()
    if not rule or not rule.semester:
        print("[SUMMARY] Không tìm thấy AttendanceRule.semester")
        return

    semester = rule.semester

    # ❗ Kiểm tra checkin_time có nằm trong khoảng thời gian của semester không
    checkin_date = instance.checkin_time.date()
    if not (semester.start_date <= checkin_date <= semester.end_date):
        print(f"[SUMMARY] Bỏ qua: {instance.student.username} checkin {checkin_date} ngoài học kỳ {semester.name}")
        return

    # Cập nhật hoặc tạo mới AttendanceSummary
    summary, _ = AttendanceSummary.objects.get_or_create(
        student=instance.student,
        semester=semester,
        defaults={"total_minutes": 0}
    )
    summary.total_minutes += duration
    summary.save()

    print(f"[SUMMARY] Updated {summary.student.username} - {semester.name}: {summary.total_minutes} phút")
