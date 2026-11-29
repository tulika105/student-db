import os
import redis
import json
from dotenv import load_dotenv

load_dotenv()

# Connect to Redis
redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "127.0.0.1"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    decode_responses=True,
    protocol=2
)


def get_redis():
    return redis_client


def set_cache(key, data, ttl=60):
    """
    Save data to Redis cache.
    - key: the cache key (like a label)
    - data: Python list/dict — gets converted to JSON string for storage
    - ttl: time-to-live in seconds (default 60s — cache expires after 1 minute)
    """
    redis_client.setex(key, ttl, json.dumps(data))


def get_cache(key):
    """
    Retrieve data from Redis cache.
    Returns None if key doesn't exist or has expired.
    """
    data = redis_client.get(key)
    if data:
        return json.loads(data)
    return None


def delete_cache(key):
    """
    Delete a specific key from cache.
    Call this after UPDATE or DELETE so stale data is removed.
    """
    redis_client.delete(key)


def flush_all_cache():
    """
    Wipe everything from cache.
    Useful during development/testing.
    """
    redis_client.flushall()