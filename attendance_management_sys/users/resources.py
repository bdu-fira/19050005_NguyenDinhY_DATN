from import_export import resources, fields
from import_export.widgets import CharWidget
from .models import User
from django.contrib.auth.hashers import make_password


class StudentResource(resources.ModelResource):
    student_id = fields.Field(
        column_name="student_id",
        attribute="student_id",
        widget=CharWidget(),
    )
    full_name = fields.Field(
        column_name="full_name",
        attribute="full_name",
        widget=CharWidget(),
    )
    faculty = fields.Field(
        column_name="faculty",
        attribute="faculty",
        widget=CharWidget(),
    )
    student_class = fields.Field(
        column_name="student_class",
        attribute="student_class",
        widget=CharWidget(),
    )
    academic_year = fields.Field(
        column_name="academic_year",
        attribute="academic_year",
        widget=CharWidget(),
    )
    username = fields.Field(
        attribute="username",
        widget=CharWidget(),
    )
    user_type = fields.Field(
        attribute="user_type",
        widget=CharWidget(),
    )

    class Meta:
        model = User
        import_id_fields = ("student_id",)
        fields = (
            "student_id", "full_name", "faculty", "student_class", 
            "academic_year", "username", "user_type", "password"
        )
        skip_unchanged = True
        report_skipped = True

    def before_import_row(self, row, **kwargs):
        """
        Tự động gán username, user_type trước khi lưu.
        """
        student_id = row.get("student_id")
        if student_id:
            row["username"] = f"{student_id}@bdu.edu.com.vn"
        
        row["user_type"] = "student"