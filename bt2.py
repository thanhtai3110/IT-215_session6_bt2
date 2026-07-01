from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]


class StudentCreate(BaseModel):
    code: str
    name: str = Field(..., min_length=1)
    email: str = Field(..., min_length=1)
    age: int = Field(..., gt=0)


@app.post("/students", tags=["Student"], summary="Thêm học viên", status_code=201)
def add_student(student: StudentCreate):

    # Kiểm tra trùng code
    for item in students:
        if item["code"] == student.code:
            raise HTTPException(
                status_code=400,
                detail="Student code already exists"
            )

    new_student = {
        "id": len(students) + 1,
        **student.model_dump()
    }

    students.append(new_student)

    return {
        "status_code": 201,
        "message": "Thêm học viên thành công.",
        "data": new_student
    }
@app.get("/students", tags=["Student"], summary="Lấy danh sách học viên")
def get_students(
    keyword: Optional[str] = None,
    min_age: Optional[int] = Query(None, ge=0),
    max_age: Optional[int] = Query(None, ge=0)
):

    result = students

    if keyword:
        keyword = keyword.lower()
        result = [
            s for s in result
            if keyword in s["name"].lower()
            or keyword in s["code"].lower()
            or keyword in s["email"].lower()
        ]

    if min_age is not None:
        result = [
            s for s in result
            if s["age"] >= min_age
        ]

    if max_age is not None:
        result = [
            s for s in result
            if s["age"] <= max_age
        ]

    return {
        "status_code": 200,
        "message": "Lấy danh sách học viên thành công.",
        "data": result
    }

@app.get("/students/{student_id}", tags=["Student"], summary="Lấy chi tiết học viên")
def get_student(student_id: int):

    student = next(
        (s for s in students if s["id"] == student_id),
        None
    )

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "status_code": 200,
        "message": "Lấy học viên thành công.",
        "data": student
    }


@app.put("/students/{student_id}", tags=["Student"], summary="Cập nhật học viên")
def update_student(student_id: int, payload: StudentCreate):

    student = next(
        (s for s in students if s["id"] == student_id),
        None
    )

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    for item in students:
        if item["id"] != student_id and item["code"] == payload.code:
            raise HTTPException(
                status_code=400,
                detail="Student code already exists"
            )

    student.update(payload.model_dump())

    return {
        "status_code": 200,
        "message": "Cập nhật học viên thành công.",
        "data": student
    }


@app.delete("/students/{student_id}", tags=["Student"], summary="Xóa học viên")
def delete_student(student_id: int):

    for index, student in enumerate(students):

        if student["id"] == student_id:

            deleted_student = students.pop(index)

            return {
                "status_code": 200,
                "message": "Xóa học viên thành công.",
                "data": deleted_student
            }

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )