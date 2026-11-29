import unittest
import sys
import os
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from cache import get_cache, set_cache, delete_cache, flush_all_cache, get_redis


class TestCache(unittest.TestCase):

    def setUp(self):
        """Clear all cache before each test so tests don't affect each other."""
        flush_all_cache()

    # ─── Connection ───────────────────────────────────────────────────────────

    def test_redis_connection(self):
        """Redis should respond to ping."""
        r = get_redis()
        self.assertTrue(r.ping(), "Redis should be reachable")

    # ─── set_cache / get_cache ────────────────────────────────────────────────

    def test_set_and_get_cache(self):
        """Data stored in cache should be retrievable."""
        sample = [[1, "Rahul", 21, 1, "rahul@gmail.com"]]
        set_cache("test_key", sample)
        result = get_cache("test_key")
        self.assertEqual(result, sample, "Retrieved data should match stored data")

    def test_get_cache_miss(self):
        """Getting a non-existent key should return None."""
        result = get_cache("nonexistent_key")
        self.assertIsNone(result, "Cache miss should return None")

    def test_cache_ttl_expiry(self):
        """Cache should expire after TTL seconds."""
        set_cache("ttl_key", ["some_data"], ttl=1)
        # Data exists immediately
        self.assertIsNotNone(get_cache("ttl_key"), "Cache should exist right after set")
        # Wait for TTL to expire
        time.sleep(2)
        self.assertIsNone(get_cache("ttl_key"), "Cache should be gone after TTL expires")

    def test_cache_stores_list(self):
        """Cache should handle a list of multiple rows."""
        data = [
            [1, "Rahul", 21, 1, "rahul@gmail.com"],
            [2, "Priya", 22, 2, "priya@gmail.com"],
        ]
        set_cache("multi_key", data)
        result = get_cache("multi_key")
        self.assertEqual(len(result), 2, "Should retrieve all rows from cache")

    # ─── delete_cache ─────────────────────────────────────────────────────────

    def test_delete_cache(self):
        """Deleting a key should make it unretrievable."""
        set_cache("delete_me", ["data"])
        delete_cache("delete_me")
        result = get_cache("delete_me")
        self.assertIsNone(result, "Deleted cache key should return None")

    def test_delete_nonexistent_key(self):
        """Deleting a key that doesn't exist should not raise an error."""
        try:
            delete_cache("ghost_key")
        except Exception as e:
            self.fail(f"delete_cache raised an exception on missing key: {e}")

    # ─── Integration with queries ─────────────────────────────────────────────

    def test_get_all_students_caches_result(self):
        """First call should hit DB; second call should hit cache."""
        from queries import get_all_students

        # Clear cache so first call is guaranteed a miss
        delete_cache("all_students")

        # First call — hits PostgreSQL
        result1 = get_all_students()

        # Cache should now be populated
        cached = get_cache("all_students")
        self.assertIsNotNone(cached, "Cache should be populated after first DB call")

        # Second call — should hit cache and return same data
        result2 = get_all_students()
        self.assertEqual(result1, result2, "Cached result should match DB result")

    def test_add_student_invalidates_cache(self):
        """Adding a student should clear the all_students cache."""
        from queries import get_all_students, add_student
        from db import get_connection

        # Clean up any leftover data from previous runs first
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM students WHERE email = 'cachetest@test.com'")
        conn.commit()
        cursor.close()
        conn.close()

        # Warm up cache
        get_all_students()
        self.assertIsNotNone(get_cache("all_students"), "Cache should exist before add")

        # Add a student — this should bust the cache
        add_student("CacheTest", 20, 1, "cachetest@test.com")
        self.assertIsNone(get_cache("all_students"), "Cache should be cleared after add")

        # Cleanup after test
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM students WHERE email = 'cachetest@test.com'")
        conn.commit()
        cursor.close()
        conn.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
