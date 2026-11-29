import unittest
import psycopg
import sys
import os

# Allow imports from the parent folder (db.py lives there)
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from db import get_connection


class TestDatabaseConnection(unittest.TestCase):

    def test_connection_succeeds(self):
        """Database connection should succeed with correct credentials."""
        conn = get_connection()
        self.assertIsNotNone(conn, "Connection should not be None")
        conn.close()

    def test_connection_is_open(self):
        """Connection should be open (not closed) right after connecting."""
        conn = get_connection()
        self.assertFalse(conn.closed, "Connection should be open")
        conn.close()

    def test_connection_closes_cleanly(self):
        """Connection should close without errors."""
        conn = get_connection()
        conn.close()
        self.assertTrue(conn.closed, "Connection should be closed after .close()")

    def test_correct_database(self):
        """Should be connected to 'student_db' and not any other database."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT current_database()")
        db_name = cursor.fetchone()[0]
        self.assertEqual(db_name, "student_db", f"Expected 'student_db' but got '{db_name}'")
        cursor.close()
        conn.close()

    def test_tables_exist(self):
        """Both 'students' and 'courses' tables must exist in the database."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT table_name FROM information_schema.tables
            WHERE table_schema = 'public'
        """)
        tables = [row[0] for row in cursor.fetchall()]
        self.assertIn("students", tables, "'students' table is missing")
        self.assertIn("courses", tables, "'courses' table is missing")
        cursor.close()
        conn.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
