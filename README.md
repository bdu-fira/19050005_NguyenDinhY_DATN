
# ỨNG DỤNG NHẬN DẠNG KHUÔN MẶT HỖ TRỢ TỰ ĐỘNG TÍNH GIỜ THƯ VIỆN CHO SINH VIÊN ĐẠI HỌC BÌNH DƯƠNG

**Sinh viên thực hiện:** Nguyễn Đình Ý  
**Giảng viên hướng dẫn:** ThS. Dương Anh Tuấn

## Tổng quan hệ thống

Hệ thống bao gồm 4 thành phần chính:
- **face_identification_core**: AI Core xử lý nhận dạng khuôn mặt
- **mobile_application**: Ứng dụng di động giả lập thiết bị quét khuôn mặt
- **attendance_management_sys**: Hệ thống quản lý thông tin và điểm danh
- **Redis**: Cơ sở dữ liệu cache

## Yêu cầu hệ thống

- Python 3.8+
- Node.js 16+
- Redis Server
- Expo CLI (cho mobile app)

## Hướng dẫn cài đặt

### 1. Cài đặt Redis Server

Redis chạy trên port 6379 (mặc định).

**Trên Windows (sử dụng Memurai):**
1. Tải và cài đặt Memurai từ: https://www.memurai.com/
2. Khởi động Memurai service
3. Kiểm tra kết nối: `redis-cli ping`

**Trên Linux/macOS:**
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install redis-server
sudo systemctl start redis-server

# macOS (với Homebrew)
brew install redis
brew services start redis
```

### 2. Cài đặt AI Core (face_identification_core)

```bash
# Di chuyển vào thư mục AI Core
cd face_identification_core

# Tạo môi trường ảo
virtualenv aienv

# Kích hoạt môi trường ảo
# Windows:
aienv\Scripts\activate
# Linux/macOS:
source aienv/bin/activate

# Cài đặt thư viện
pip install -r requirements.txt

# Khởi chạy server AI Core
uvicorn app:api --host 0.0.0.0 --port 8000
```

Server AI Core sẽ chạy tại: `http://localhost:8000`

### 3. Cài đặt Hệ thống quản lý thông tin (attendance_management_sys)

```bash
# Di chuyển vào thư mục hệ thống quản lý
cd attendance_management_sys

# Tạo môi trường ảo
virtualenv env

# Kích hoạt môi trường ảo
# Windows:
env\Scripts\activate
# Linux/macOS:
source env/bin/activate

# Cài đặt thư viện
pip install -r requirements.txt

# Khởi chạy stream worker (terminal 1)
python manage.py stream_worker

# Khởi chạy web server (terminal 2)
python manage.py runserver 0.0.0.0:8001
```

Hệ thống quản lý sẽ chạy tại: `http://localhost:8001`

### 4. Cài đặt Mobile App (mobile_application)

```bash
# Di chuyển vào thư mục mobile app
cd mobile_application

# Cài đặt dependencies
npm install

# Khởi chạy Expo development server
npx expo start
```

**Chạy app trên thiết bị:**
1. Cài đặt ứng dụng **Expo Go** trên điện thoại
2. Quét mã QR hiển thị trên terminal/browser
3. App sẽ được tải và chạy trên thiết bị


## Tính năng chính

- ✅ Nhận dạng khuôn mặt real-time
- ✅ Check-in/Check-out tự động
- ✅ Quản lý thông tin sinh viên  
- ✅ Báo cáo thống kê giờ học
- ✅ Giao diện mobile thân thiện
- ✅ Hệ thống cache Redis

## Liên hệ hỗ trợ

**Sinh viên thực hiện:** Nguyễn Đình Ý  
**Giảng viên hướng dẫn:** ThS. Dương Anh Tuấn

---

© 2024 - Đại học Bình Dương - Đồ án tốt nghiệp
