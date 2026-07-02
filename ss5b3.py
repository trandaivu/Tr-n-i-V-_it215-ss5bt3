# Phần 1. Phân tích và thiết kế giải pháp
# 1. Phân tích bài toán
# a. Input của API

# API sử dụng phương thức:

# POST /registrations

# Dữ liệu gửi lên (JSON):

# {
#     "student_id": 1,
#     "course_id": 2
# }

# Ý nghĩa:

# student_id: ID của học viên muốn đăng ký.
# course_id: ID của khóa học muốn đăng ký.
# b. Output khi thành công

# Nếu đăng ký hợp lệ:

# Tạo bản ghi đăng ký mới.
# Trả về mã trạng thái 201 Created.

# Ví dụ:

# {
#     "id": 3,
#     "student_id": 3,
#     "course_id": 2
# }

# Status Code:

# 201 Created
# c. Output khi thất bại

# Có các trường hợp sau:

# Student không tồn tại
# {
#     "detail": "Student not found"
# }

# Status Code:

# 404 Not Found
# Course không tồn tại
# {
#     "detail": "Course not found"
# }

# Status Code:

# 404 Not Found
# Đăng ký trùng
# {
#     "detail": "Student already registered this course"
# }

# Status Code:

# 400 Bad Request
# Khóa học đã đầy
# {
#     "detail": "Course is full"
# }

# Status Code:

# 400 Bad Request
# 2. Đề xuất giải pháp

# Quy trình xử lý của API:

# Bước 1

# Nhận dữ liệu từ client.


# Bước 2

# Kiểm tra student_id có tồn tại hay không.

# Không tồn tại → báo lỗi.


# Bước 3

# Kiểm tra course_id có tồn tại hay không.

# Không tồn tại → báo lỗi.


# Bước 4

# Kiểm tra học viên đã đăng ký khóa học này chưa.

# Nếu có → báo lỗi "Student already registered this course".


# Bước 5

# Đếm số lượng học viên đã đăng ký khóa học.

# Nếu:

# Số lượng >= capacity

# → báo lỗi "Course is full".


# Bước 6

# Sinh ID mới.


# Bước 7

# Lưu vào danh sách registrations.


# Bước 8

# Trả về dữ liệu mới cùng status code 201 Created.



# Phần 2. Triển khai code
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()

students = [
    {"id": 1, "name": "Nguyen Van A"},
    {"id": 2, "name": "Tran Thi B"},
    {"id": 3, "name": "Le Van C"}
]

courses = [
    {"id": 1, "name": "FastAPI Basic", "capacity": 2},
    {"id": 2, "name": "Python OOP", "capacity": 2}
]

registrations = [
    {"id": 1, "student_id": 1, "course_id": 1},
    {"id": 2, "student_id": 2, "course_id": 1}
]


class RegistrationCreate(BaseModel):
    student_id: int
    course_id: int


@app.post("/registrations", status_code=status.HTTP_201_CREATED)
def create_registration(registration: RegistrationCreate):

    # Kiểm tra student tồn tại
    student = next(
        (s for s in students if s["id"] == registration.student_id),
        None
    )

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    # Kiểm tra course tồn tại
    course = next(
        (c for c in courses if c["id"] == registration.course_id),
        None
    )

    if course is None:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )

    # Kiểm tra đăng ký trùng
    for r in registrations:
        if (
            r["student_id"] == registration.student_id
            and
            r["course_id"] == registration.course_id
        ):
            raise HTTPException(
                status_code=400,
                detail="Student already registered this course"
            )

    # Kiểm tra sĩ số khóa học
    total = 0
    for r in registrations:
        if r["course_id"] == registration.course_id:
            total += 1

    if total >= course["capacity"]:
        raise HTTPException(
            status_code=400,
            detail="Course is full"
        )

    # Sinh ID mới
    new_id = max(r["id"] for r in registrations) + 1

    new_registration = {
        "id": new_id,
        "student_id": registration.student_id,
        "course_id": registration.course_id
    }

    registrations.append(new_registration)

    return new_registration