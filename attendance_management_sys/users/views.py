from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login
from django.contrib import messages
from .forms import LoginForm
from .models import User

def login_view(request):
    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            print("Form hợp lệ")
            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")
            print("Username nhập:", username)

            user = authenticate(request, username=username, password=password)
            print("User sau authenticate:", user)

            if user is not None:
                auth_login(request, user)
                print("Login thành công:", user)
                if user.user_type == "student":
                    return redirect("attendance:student_dashboard")
                elif user.user_type == "librarian":
                    return redirect("attendance:attendance")
                elif user.is_superuser:
                    return redirect("admin:index")
            else:
                messages.error(request, "Sai tài khoản hoặc mật khẩu!")
        else:
            print("Form không hợp lệ:", form.errors)
            messages.error(request, "Thông tin không hợp lệ, vui lòng thử lại!")
    else:
        form = LoginForm()

    return render(request, "users/login.html", {"form": form})

# Create your views here.
def home_redirect(request):
    if request.user.is_authenticated:
        if request.user.user_type == "student":
            return redirect("attendance:student_dashboard")
        elif request.user.user_type == "librarian":
            return redirect("attendance:attendance")
        else:
            return redirect("users:login")  # hoặc một trang mặc định khác
    return redirect("users:login")