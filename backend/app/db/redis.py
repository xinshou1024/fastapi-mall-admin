import redis

from app.core.config import settings

_redis = None

def get_redis() -> redis.Redis:
    global _redis

    if _redis is None:
        _redis = redis.from_url(
            settings.REDIS_URL, 
            decode_responses=True,
            health_check_interval=30,
            max_connections=20,
        )
    
    return _redis