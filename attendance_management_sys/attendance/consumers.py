import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from .models import AttendanceRecord


class AttendanceConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add("attendance_group", self.channel_name)
        await self.accept()
        print("Client connected!")

        # Query tất cả AttendanceRecord từ DB gửi về client
        records = await self.get_all_records()
        await self.send(text_data=json.dumps({
            "event": "initial_data",
            "records": records
        }))
        print("Sent initial records to client")

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard("attendance_group", self.channel_name)
        print("Client disconnected!")

    async def attendance_event(self, event):
        """
        Nhận signal từ post_save (AttendanceRecord)
        """
        print("Full event received:", event)

        # Chỉ lấy data gửi đi
        data = event.get("data", {})

        try:
            await self.send(text_data=json.dumps({
                "student_code": data.get("student_code"),
                "checkin_time": data.get("checkin_time"),
                "checkout_time": data.get("checkout_time"),
                "duration_minutes": data.get("duration_minutes"),
                "event": data.get("event"),
            }))
            print("Data sent to client successfully:", data)
        except Exception as e:
            print(f"Error sending data to client: {e}")

    async def receive(self, text_data):
        print("Received message from client:", text_data)

    @database_sync_to_async
    def get_all_records(self):
        qs = AttendanceRecord.objects.select_related("student").all().order_by("-checkin_time")
        records = []
        for r in qs:
            records.append({
                "student_code": r.student.student_id,
                "checkin_time": r.checkin_time.isoformat(),
                "checkout_time": r.checkout_time.isoformat() if r.checkout_time else None,
                "duration_minutes": r.duration_minutes,
            })
        return records
