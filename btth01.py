from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI(title='API Course Management')

class CreateCourse(BaseModel):
    id: int
    code: str = Field(min_length=1)
    name: str = Field(min_length=1)
    duration: int = Field(gt=0)
    fee: float = Field(ge=0)
    
class UpdateCourse(BaseModel):
    code: str = Field(min_length=1)
    name: str = Field(min_length=1)
    duration: int = Field(gt=0)
    fee: float = Field(ge=0)

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]

@app.get('/courses')
def get_courses(keyword: Optional[str] = None, min_fee: Optional[float] = None, max_fee: Optional[float] = None):
    if keyword is None and min_fee is None and max_fee is None:
        return {
            'message': 'Danh sách khóa học',
            'data': courses
        }
    filtered_courses = courses
    if keyword:
        filtered_courses = [
            course for course in filtered_courses 
            if keyword.lower().strip() in course['code'].lower() or keyword.lower() in course['name'].lower()
        ]
    if min_fee is not None:
        filtered_courses = [course for course in filtered_courses if course['fee'] >= min_fee]
    if max_fee is not None:
        filtered_courses = [course for course in filtered_courses if course['fee'] <= max_fee]
    return {
        'message': 'Lấy danh sách khóa học thành công',
        'data': filtered_courses
    }
    
@app.post('/courses')
def create_course(new_course: CreateCourse):
    clean_code = new_course.code.strip()
    clean_name = new_course.name.strip()
    if not clean_code or not clean_name:
        raise HTTPException(status_code=400, detail="Mã hoặc Tên khóa học không để trống")
    for course in courses:
        if course['id'] == new_course.id or course['code'] == new_course.code:
            raise HTTPException(status_code=400, detail="ID hoặc Mã khóa học (code) đã tồn tại")
    course_dict = {
        'id': new_course.id,
        'code': clean_code,
        'name': clean_name,
        'duration': new_course.duration,
        'fee': new_course.fee        
    }
    courses.append(course_dict)
    return {
        'message': 'Thêm khóa học thành công',
        'data': course_dict
    }
    
@app.get('/courses/{course_id}')
def get_course(course_id: int):
    for course in courses:
        if course_id == course['id']:
            return {
                'message': 'Tìm thấy khóa học',
                'data': course
            }
    raise HTTPException(status_code=404, detail="Course not found")
    
@app.put('/courses/{course_id}')
def update_course(course_id: int, edit_course: UpdateCourse):
    clean_code = edit_course.code.strip()
    clean_name = edit_course.name.strip()
    if not clean_code or not clean_name:
        raise HTTPException(status_code=400, detail="Mã hoặc Tên khóa học không để trống")
    for course in courses:
        if course_id == course['id']:
            for cor in courses:
                if cor['id'] != course_id and cor['code'] == edit_course.code:
                    raise HTTPException(status_code=400, detail="Mã khóa học (code) đã tồn tại ở khóa học khác")
            course['code'] = clean_code
            course['name'] = clean_name
            course['duration'] = edit_course.duration
            course['fee'] = edit_course.fee
            return {
                'message': 'Cập nhật khóa học thành công',
                'data': course
            }
    raise HTTPException(status_code=404, detail="Course not found")
    
@app.delete('/courses/{course_id}')
def delete_course(course_id: int):
    for course in courses:
        if course_id == course['id']:
            courses.remove(course)
            return {
                'message': 'Xóa khóa học thành công',
                'data': course
            }
    raise HTTPException(status_code=404, detail="Course not found")