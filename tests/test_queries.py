import unittest
import sys
import os

# Allow imports from the parent folder
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from queries import get_all_students, get_student, add_student, update_student_age, delete_student
from db import get_connection


class TestQueries(unittest.TestCase):

    # ─── Helpers ──────────────────────────────────────────────────────────────

    def _get_student_by_email(self, email):
        """Helper: fetch a student directly by email for verification."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students WHERE email = %s", (email,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result

    def _delete_by_email(self, email):
        """Helper: clean up a test student by email after each test."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM students WHERE email = %s", (email,))
        conn.commit()
        cursor.close()
        conn.close()

    # ─── READ Tests ───────────────────────────────────────────────────────────

    def test_get_all_students_returns_list(self):
        """get_all_students() should return a list."""
        result = get_all_students()
        self.assertIsInstance(result, list, "Should return a list")

    def test_get_all_students_not_empty(self):
        """Database should have at least one student (sample data)."""
        result = get_all_students()
        self.assertGreater(len(result), 0, "Students table should not be empty")

    def test_get_student_valid_id(self):
        """get_student(1) should return a tuple with 5 columns."""
        result = get_student(1)
        self.assertIsNotNone(result, "Student with ID 1 should exist")
        self.assertEqual(len(result), 5, "Each student row should have 5 columns: id, name, age, course_id, email")

    def test_get_student_invalid_id(self):
        """get_student(99999) should return None for non-existent ID."""
        result = get_student(99999)
        self.assertIsNone(result, "Non-existent student should return None")

    # ─── CREATE Tests ─────────────────────────────────────────────────────────

    def test_add_student_success(self):
        """Adding a valid student should persist them in the database."""
        add_student("TestUser", 20, 1, "testuser_unique@test.com")
        result = self._get_student_by_email("testuser_unique@test.com")
        self.assertIsNotNone(result, "Student should be in database after add")
        self.assertEqual(result[1], "TestUser", "Name should match")
        self.assertEqual(result[2], 20, "Age should match")
        # Cleanup
        self._delete_by_email("testuser_unique@test.com")

    def test_add_student_duplicate_email(self):
        """Adding a student with a duplicate email should not crash — error handled internally."""
        add_student("Duplicate1", 21, 1, "dup@test.com")
        # This should NOT raise an exception — error is caught inside add_student
        try:
            add_student("Duplicate2", 22, 1, "dup@test.com")
        except Exception as e:
            self.fail(f"add_student raised an exception instead of handling it: {e}")
        # Cleanup
        self._delete_by_email("dup@test.com")

    def test_add_student_invalid_course(self):
        """Adding a student with a non-existent course_id should not crash."""
        try:
            add_student("Ghost", 20, 9999, "ghost_test@test.com")
        except Exception as e:
            self.fail(f"add_student raised an exception instead of handling it: {e}")

    # ─── UPDATE Tests ─────────────────────────────────────────────────────────

    def test_update_student_age(self):
        """update_student_age() should correctly update the age in the database."""
        add_student("UpdateMe", 18, 1, "updateme@test.com")
        student = self._get_student_by_email("updateme@test.com")
        student_id = student[0]

        update_student_age(student_id, 30)

        updated = self._get_student_by_email("updateme@test.com")
        self.assertEqual(updated[2], 30, "Age should be updated to 30")
        # Cleanup
        self._delete_by_email("updateme@test.com")

    # ─── DELETE Tests ─────────────────────────────────────────────────────────

    def test_delete_student(self):
        """delete_student() should remove the student from the database."""
        add_student("DeleteMe", 22, 1, "deleteme@test.com")
        student = self._get_student_by_email("deleteme@test.com")
        student_id = student[0]

        delete_student(student_id)

        result = self._get_student_by_email("deleteme@test.com")
        self.assertIsNone(result, "Student should not exist after deletion")

    def test_delete_nonexistent_student(self):
        """Deleting a non-existent student should not crash."""
        try:
            delete_student(99999)
        except Exception as e:
            self.fail(f"delete_student raised an exception for non-existent ID: {e}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
