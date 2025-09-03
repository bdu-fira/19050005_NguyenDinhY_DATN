from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models

class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, username, password=None, **extra_fields):
        """
        Tạo user bình thường
        """
        if not username:
            raise ValueError("User must have a username")
        
        # Đảm bảo password không rỗng
        if password == None:
            password = "daihocbinhduong"  # password mặc định
            
        user = self.model(username=username, **extra_fields)
        user.set_password(password)  # Quan trọng: hash password
        user.save(using=self._db)
        return user

    def create_superuser(self, username, password=None, **extra_fields):
        """
        Tạo superuser (admin Django)
        """
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("user_type", "Admin")
        
        # Đảm bảo superuser có password
        if not password:
            raise ValueError("Superuser must have a password")
            
        return self.create_user(username, password, **extra_fields)

    def create_student(self, username, password="daihocbinhduong", full_name=None, 
                      student_id=None, faculty=None, student_class=None, 
                      academic_year=None, **extra_fields):
        """
        Tạo user loại Student
        """
        extra_fields.setdefault("user_type", "student")
        
        # Tạo user trước
        user = self.create_user(username, password, **extra_fields)
        
        # Cập nhật thông tin sinh viên
        user.full_name = full_name
        user.student_id = student_id
        user.faculty = faculty
        user.student_class = student_class
        user.academic_year = academic_year
        user.save(using=self._db)
        return user

    def create_librarian(self, username, password=None, **extra_fields):
        """
        Tạo user loại Librarian
        """
        extra_fields.setdefault("user_type", "librarian")
        
        # Đảm bảo librarian có password
        if not password:
            password = "daihocbinhduong"
            
        return self.create_user(username, password, **extra_fields)


class User(AbstractUser):
    USER_TYPE_CHOICES = (
        ('student', 'Student'),
        ('librarian', 'Librarian'),
    )

    user_type = models.CharField(
        max_length=20,
        choices=USER_TYPE_CHOICES,
        default='student'
    )

    # Thông tin sinh viên
    full_name = models.CharField(max_length=150, blank=True)
    student_id = models.CharField(max_length=20, blank=True, null=True, unique=True)
    faculty = models.CharField(max_length=100, blank=True, null=True)
    student_class = models.CharField(max_length=100, blank=True, null=True)
    academic_year = models.CharField(max_length=20, blank=True, null=True)

    objects = UserManager()

    def save(self, *args, **kwargs):
        # Đảm bảo password được hash khi save
        if self.password and not self.password.startswith('pbkdf2_'):
            self.set_password(self.password)
        super().save(*args, **kwargs)

    def __str__(self):
        if self.is_superuser:
            return f"{self.username} (Superuser)"
        return f"{self.username} ({self.get_user_type_display()})"
