# from fastapi import FastAPI

# app = FastAPI()
# @app.get("/")
# def root():
#     return {"message": "Welcome to the FastAPI"}

# @app.get("/users")
# def get_users():
#     return {"message": "This is the users data"}


from fastapi import FastAPI
import psycopg2
from pydantic import BaseModel
import os
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db_connection():
    database_url = os.getenv("DATABASE_URL")
    if database_url:
        return psycopg2.connect(database_url)

    return psycopg2.connect(
        host=os.getenv("HOST", "localhost"),
        port=os.getenv("PORT", "5432"),
        database=os.getenv("DATABASE", "postgres"),
        user=os.getenv("USER", "postgres"),
        password=os.getenv("PASSWORD", ""),
    )


try:
    connection = get_db_connection()
    cursor = connection.cursor()
except Exception as exc:
    connection = None
    cursor = None
    print("Database connection failed:", exc)

# class base validation

class Student(BaseModel):
    id: int = None
    name: str = None
    course: str = None

# get all students
@app.get("/students")
def get_students():
    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()
    print(students)
    result = []
    for student in students:
        result.append(
            {
                "id": student[0],
                "name": student[1],
                "course": student[2],
                
            }
        )
            
    return result


# get single student by id
@app.get("/students/{id}")
def get_student(id: int):
    cursor.execute("SELECT * FROM students WHERE id = %s", (id,))
    student = cursor.fetchone()
    return {
        "id": student[0], 
        "name": student[1],
        "course": student[2]
    }
# create a new student
@app.post("/students")
def create_student(student: Student):
    # print(student.id)
    # print(student.name)
    # print(student.course)
    cursor.execute(
        "INSERT INTO students (id, name, course) VALUES (%s, %s, %s)",
        (student.id, student.name, student.course)
    )
    connection.commit()
    return {"message": "Student record created successfully"}

# replace a student
@app.put("/students/{id}")
def replace_student(id: int, student: Student):
    # print(student.id)
    # print(student.name)     
    # print(student.course)
    cursor.execute(
        "UPDATE students SET id = %s, name = %s, course = %s WHERE id = %s",
        (student.id, student.name, student.course, id)
    )
    connection.commit()
    return {"message": "Student record replaced successfully"}



# update a student
@app.patch("/students/{id}")
def update_student(id: int, student: Student):
    # print(student.id)
    # print(student.name)     
    # print(student.course)
    # cursor.execute(
    #     "UPDATE students SET id = %s, name = %s, course = %s WHERE id = %s",
    #     (student.id, student.name, student.course, id)
    # )
    # connection.commit()
    # return {"message": "Student record updated successfully"}
  
    if student.id is not None:
        cursor.execute(
            "update students set id = %s where id = %s",
            (student.id, id)
        )
    if student.name is not None:
        cursor.execute(
            "update students set name = %s where id = %s",
            (student.name, id)
        )
    if student.course is not None:
        cursor.execute(
            "update students set course = %s where id = %s",
            (student.course, id)
        )
    connection.commit()
    return {"message": "Student record updated successfully"}


# delete a student
@app.delete("/students/{id}")
def delete_student(id: int):
    if id is not None:
        cursor.execute("DELETE FROM students WHERE id = %s", (id,))
        connection.commit()
        return {"message": "Student record deleted successfully"}
    return {"message": "Invalid student ID"}