from flask_redis import FlaskRedis
import json
import time

# Redis client used across all controllers for caching
redis_store = FlaskRedis(decode_responses=True)


def fetch_cached(key):
    raw = redis_store.get(key)
    if raw is None:
        return None
    try:
        return json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return None


def store_cached(key, data, ttl_seconds):
    serialized = json.dumps(data, default=str)
    redis_store.setex(key, ttl_seconds, serialized)


def drop_cache(*keys):
    if not keys:
        return
    redis_store.delete(*keys)


def ping_redis():
    try:
        return redis_store.ping()
    except Exception:
        return False
