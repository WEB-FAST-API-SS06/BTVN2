from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional, List

app = FastAPI()

# Dữ liệu mẫu
students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]

# Pydantic model để validate dữ liệu đầu vào
class Student(BaseModel):
    code: str
    name: str = Field(..., min_length=1)
    email: str = Field(..., min_length=1)
    age: int = Field(..., gt=0)

@app.get("/students")
def get_students(
    keyword: Optional[str] = None, 
    min_age: Optional[int] = None, 
    max_age: Optional[int] = None
):
    result = students
    # Tìm kiếm theo keyword
    if keyword:
        kw = keyword.lower()
        result = [s for s in result if kw in s["code"].lower() or kw in s["name"].lower() or kw in s["email"].lower()]
    # Lọc theo độ tuổi
    if min_age is not None:
        result = [s for s in result if s["age"] >= min_age]
    if max_age is not None:
        result = [s for s in result if s["age"] <= max_age]
    return result

@app.post("/students", status_code=status.HTTP_201_CREATED)
def create_student(student: Student):
    # Kiểm tra trùng code
    if any(s["code"] == student.code for s in students):
        raise HTTPException(status_code=400, detail="Student code already exists")
    
    new_id = len(students) + 1
    new_student = student.dict()
    new_student["id"] = new_id
    students.append(new_student)
    return new_student

@app.get("/students/{student_id}")
def get_student_detail(student_id: int):
    student = next((s for s in students if s["id"] == student_id), None)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student

@app.put("/students/{student_id}")
def update_student(student_id: int, student_data: Student):
    student = next((s for s in students if s["id"] == student_id), None)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    # Cập nhật thông tin
    student.update(student_data.dict())
    return {"message": "Update success", "student": student}

@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    student = next((s for s in students if s["id"] == student_id), None)
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    students.remove(student)
    return {"message": "Delete success"}