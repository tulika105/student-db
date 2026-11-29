import psycopg
from db import get_connection
from queries import get_all_students, get_student, add_student, update_student_age, delete_student

try:
    connection = get_connection()
    print("Database connected successfully!")
    connection.close()

except psycopg.OperationalError as e:
    print("Connection failed!")
    print(f"Reason: {e}")
    exit()

# READ all
print("\n--- All Students ---")
students = get_all_students()
for s in students:
    print(s)

# READ one
print("\n--- Student with ID 1 ---")
print(get_student(1))

# CREATE
print("\n--- Adding new student ---")
add_student("Karan", 22, 2, "karan@gmail.com")
print("Student added!")

# Verify add
print("\n--- All Students after add ---")
for s in get_all_students():
    print(s)

# UPDATE
print("\n--- Updating Karan's age ---")
update_student_age(7, 25)
print("Updated!")

# DELETE
print("\n--- Deleting Karan ---")
delete_student(7)
print("Deleted!")

# Final state
print("\n--- Final Student List ---")
for s in get_all_students():
    print(s)


# Test duplicate email
print("\n--- Test duplicate email ---")
add_student("Clone", 20, 1, "rahul@gmail.com")  # already exists!

# Test invalid course_id
print("\n--- Test invalid course ---")
add_student("Ghost", 20, 99, "ghost@gmail.com")  # course 99 doesn't exist!