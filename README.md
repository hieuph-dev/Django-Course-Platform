# Course Platform - Nền tảng học trực tuyến

Nền tảng học trực tuyến được xây dựng bằng Django REST Framework, cho phép tạo, quản lý và theo dõi các khóa học trực tuyến.

## Tổng quan dự án

### Kiến trúc hệ thống

- **Backend**: Django REST Framework
- **Database**: PostgreSQL
- **Authentication**: JWT Token
- **File Storage**: Local storage (có thể mở rộng cloud storage)

### Chức năng chính

- 🔐 **Authentication**: Đăng ký, đăng nhập, quản lý tài khoản
- 👥 **User Management**: Phân quyền người dùng (Admin, Instructor, Student)
- 📚 **Course Management**: Tạo, quản lý khóa học và bài học
- 📊 **Learning Progress**: Theo dõi tiến độ học tập
- 🏆 **Certificates**: Cấp chứng chỉ khi hoàn thành khóa học
- ⭐ **Reviews**: Đánh giá và nhận xét khóa học

## Công nghệ sử dụng

### Backend Framework

- **Django 4.2.7**: Web framework chính
- **Django REST Framework 3.14.0**: API REST framework
- **PostgreSQL**: Cơ sở dữ liệu chính

### Authentication & Security

- **djangorestframework-simplejwt 5.3.0**: JWT authentication
- **django-cors-headers 4.3.1**: CORS middleware

### Other Libraries

- **python-decouple 3.8**: Quản lý environment variables
- **Pillow 10.0.1**: Xử lý hình ảnh

## Cấu trúc dự án

```
course_platform/
├── apps/
│   ├── authentication/     # Xác thực và phân quyền
│   ├── users/             # Quản lý người dùng
│   ├── courses/           # Quản lý khóa học
│   └── learning/          # Theo dõi học tập
├── course_platform/       # Cấu hình Django
├── utils/                 # Utilities và helpers
├── media/                 # File uploads
├── static/                # Static files
├── templates/             # HTML templates
└── requirements.txt       # Dependencies

```

### Apps chính

### 1. Authentication (`apps/authentication/`)

- Đăng nhập/đăng xuất với JWT
- Đăng ký tài khoản mới
- Refresh token
- Profile management

### 2. Users (`apps/users/`)

- Model User tùy chỉnh với roles
- Profile management
- Change password
- List instructors

### 3. Courses (`apps/courses/`)

- **Models**: Category, Course, Lesson, Review
- Quản lý danh mục khóa học
- CRUD khóa học và bài học
- System đánh giá và review
- Filter, search, pagination

### 4. Learning (`apps/learning/`)

- **Models**: Enrollment, LessonProgress, Certificate
- Đăng ký khóa học
- Theo dõi tiến độ học tập
- Tự động cấp chứng chỉ
- Dashboard học tập

## Cài đặt và chạy dự án

### 1. Prerequisites

- Python 3.8+
- PostgreSQL
- pip

### 2. Clone repository

```bash
git clone https://github.com/hieuph-dev/Django-Course-Platform.git
cd course_platform

```

### 3. Tạo virtual environment

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# hoặc
venv\Scripts\activate     # Windows

```

### 4. Cài đặt dependencies

```bash
pip install -r requirements.txt
# Do psycopg2 khong tuong thich nen phai cai rieng
pip install psycopg2-binary==2.9.9 --only-binary :all: 
```

### 5. Cấu hình environment variables

Tạo file `.env` trong thư mục root:

```bash
# Database
DB_NAME=course_platform
DB_USER=your_username
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432

# Django
SECRET_KEY= 
DEBUG=True

```

### 6. Cấu hình database

```bash
# Tạo database PostgreSQL
createdb course_platform

# Run migrations
python manage.py makemigrations
python manage.py migrate

```

### 7. Tạo superuser

```bash
python manage.py createsuperuser (K can tao cx dc)

```

### 8. Chạy development server

```bash
python manage.py runserver

```

Server sẽ chạy tại: `http://localhost:8000`

## API Endpoints

### Authentication

- `POST /api/auth/login/` - Đăng nhập
- `POST /api/auth/register/` - Đăng ký
- `POST /api/auth/logout/` - Đăng xuất
- `POST /api/auth/refresh/` - Refresh token
- `GET /api/auth/profile/` - Get profile

### Users

- `GET /api/users/profile/` - Profile người dùng
- `PUT /api/users/profile/update/` - Cập nhật profile
- `POST /api/users/change-password/` - Đổi mật khẩu
- `GET /api/users/instructors/` - Danh sách giảng viên

### Courses

- `GET /api/courses/` - Danh sách khóa học
- `GET /api/courses/featured/` - Khóa học nổi bật
- `GET /api/courses/{slug}/` - Chi tiết khóa học
- `POST /api/courses/create/` - Tạo khóa học
- `GET /api/courses/categories/` - Danh mục khóa học

### Learning

- `GET /api/learning/dashboard/` - Dashboard học tập
- `GET /api/learning/enrollments/` - Khóa học đã đăng ký
- `POST /api/learning/enroll/{course_slug}/` - Đăng ký khóa học
- `GET /api/learning/certificates/` - Chứng chỉ của user

## Phân quyền người dùng

### Roles

- **admin**: Quản trị viên - full quyền
- **instructor**: Giảng viên - tạo và quản lý khóa học
- **student**: Học viên - đăng ký và học khóa học
- **guest**: Khách - chỉ xem (default)

### Permissions

- Tạo khóa học: `instructor`, `admin`
- Tạo bài học: Chủ sở hữu khóa học hoặc `admin`
- Xem bài học: Đã đăng ký khóa học hoặc bài học preview
- Đánh giá: Đã đăng ký khóa học

## Tính năng nổi bật

### 1. Automatic Progress Tracking

- Tự động theo dõi tiến độ học tập
- Cập nhật phần trăm hoàn thành
- Tự động cấp chứng chỉ khi hoàn thành 100%

### 2. Smart Content Access Control

- Preview lessons cho người chưa đăng ký
- Full access sau khi enroll
- Instructor có thể xem tất cả lessons của khóa học mình

### 3. Comprehensive API Response

- Unified response format
- Detailed error handling
- Pagination support

### 4. File Upload Support

- Avatar upload cho users
- Thumbnail upload cho courses
- Category images

## Development Guidelines

### Code Structure

- Sử dụng Django apps để tách biệt chức năng
- Custom response utility cho API consistency
- Serializers riêng cho read/write operations
- Permission decorators cho access control

### Database Design

- Foreign keys có proper relationships
- Unique constraints cho business logic
- Auto-generated slugs cho SEO-friendly URLs
- Soft delete pattern (is_active, is_published flags)

## Deployment Notes

### Production Settings

- Thay đổi `DEBUG = False`
- Cập nhật `ALLOWED_HOSTS`
- Sử dụng production database
- Cấu hình static/media files serving
- Setup proper logging

### Environment Variables cần thiết

```bash
SECRET_KEY=production-secret-key
DEBUG=False
DB_NAME=production_db_name
DB_USER=production_user
DB_PASSWORD=strong_password
DB_HOST=db_host
ALLOWED_HOSTS=your-domain.com

```

## Troubleshooting

### Common Issues

1. **Migration errors**: Xóa migration files và tạo lại
2. **CORS errors**: Check CORS_ALLOWED_ORIGINS trong settings
3. **JWT errors**: Kiểm tra token expiration settings
4. **File upload errors**: Kiểm tra MEDIA_ROOT permissions

### Debug Mode

- Enable DEBUG=True trong development
- Check Django admin tại `/admin/`
- Sử dụng Django shell: `python manage.py shell`

## Contributing

1. Fork the repository
2. Create feature branch
3. Make changes
4. Write tests
5. Submit pull request

## License

[No license]

---
