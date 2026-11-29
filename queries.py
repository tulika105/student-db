import psycopg
from db import get_connection
from cache import get_cache, set_cache, delete_cache


# ─── READ ───────────────────────────────────────────

def get_all_students():
    """Check cache first. If miss, query PostgreSQL and cache the result."""
    cache_key = "all_students"

    # 1. Try cache first
    cached = get_cache(cache_key)
    if cached:
        print("[CACHE HIT] Returning from Redis")
        return cached

    # 2. Cache miss — go to PostgreSQL
    print("[CACHE MISS] Querying PostgreSQL")
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM students")
        students = cursor.fetchall()
        # Convert tuples to lists so JSON round-trip stays consistent
        students_as_lists = [list(row) for row in students]
        set_cache(cache_key, students_as_lists, ttl=60)
        return students_as_lists
    except psycopg.Error as e:
        print(f"Error reading students: {e}")
        return []
    finally:
        cursor.close()
        conn.close()


def get_student(student_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM students WHERE id = %s", (student_id,))
        return cursor.fetchone()
    except psycopg.Error as e:
        print(f"Error reading student: {e}")
        return None
    finally:
        cursor.close()
        conn.close()


# ─── CREATE ─────────────────────────────────────────

def add_student(name, age, course_id, email):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO students (name, age, course_id, email) VALUES (%s, %s, %s, %s)",
            (name, age, course_id, email)
        )
        conn.commit()
        delete_cache("all_students")  # invalidate cache after write
        print(f"Student '{name}' added successfully.")
    except psycopg.errors.UniqueViolation:
        conn.rollback()
        print(f"Error: Email '{email}' already exists.")
    except psycopg.errors.ForeignKeyViolation:
        conn.rollback()
        print(f"Error: course_id '{course_id}' does not exist in courses table.")
    except psycopg.Error as e:
        conn.rollback()
        print(f"Unexpected error: {e}")
    finally:
        cursor.close()
        conn.close()


# ─── UPDATE ─────────────────────────────────────────

def update_student_age(student_id, new_age):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE students SET age = %s WHERE id = %s",
            (new_age, student_id)
        )
        conn.commit()
        delete_cache("all_students")  # invalidate cache after write
        print(f"Student ID {student_id} age updated to {new_age}.")
    except psycopg.Error as e:
        conn.rollback()
        print(f"Error updating student: {e}")
    finally:
        cursor.close()
        conn.close()


# ─── DELETE ─────────────────────────────────────────

def delete_student(student_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM students WHERE id = %s", (student_id,))
        conn.commit()
        delete_cache("all_students")  # invalidate cache after write
        print(f"Student ID {student_id} deleted.")
    except psycopg.Error as e:
        conn.rollback()
        print(f"Error deleting student: {e}")
    finally:
        cursor.close()
        conn.close()
