import json
from typing import Any

from app.db.redis import get_redis
from app.core.config import settings

CACHE_PREFIX = "shop:"
DEFAULT_TTL = settings.REDIS_CACHE_EXPIRE_SECONDS  # 默认缓存时间（秒）


def _build_key(key: str) -> str:
    """给 key 加上项目前缀，避免和其他系统冲突"""
    return key if key.startswith(CACHE_PREFIX) else f"{CACHE_PREFIX}{key}"


def get(key: str) -> Any | None:
    """从缓存读取，自动 JSON 反序列化"""
    r = get_redis()
    value = r.get(_build_key(key))
    if value is None:
        return 
    
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return None

def set(key: str, value: Any, ttl: int | None = DEFAULT_TTL) -> None:
    """写入缓存，自动 JSON 序列化"""
    r = get_redis()
    data = json.dumps(value, ensure_ascii=False)

    if ttl is None:
        r.set(_build_key(key), data)
    else:
        r.set(_build_key(key), data, ex=ttl)


def delete(key: str) -> None:
    """删除缓存"""
    r = get_redis()
    r.delete(_build_key(key))


def exists(key: str) -> bool:
    """判断 key 是否存在"""
    r = get_redis()
    return r.exists(_build_key(key)) > 0


def expire(key: str, ttl: int) -> None:
    """更新过期时间"""
    r = get_redis()
    r.expire(_build_key(key), ttl)


def delete_pattern(pattern: str) -> int:
    """按模式批量删除，如 'user:*'，返回删除的 key 数量"""
    r = get_redis()
    full_pattern = _build_key(pattern)

    # keys尽量不要在生产环境用,keys会扫描整个redis key空间,数据量一大,可能会阻塞Redis
    delete_count = 0
    cursor = 0

    while True:
        cursor, keys = r.scan(cursor=cursor, match=full_pattern, delete_count=500)

        if keys:
            delete_count += r.delete(*keys)
        
        if cursor == 0:
            break
    
    return delete_count


def incr(key: str, amount: int = 1) -> int:
    """自增，适合计数场景"""
    r = get_redis()
    return r.incrby(_build_key(key), amount)
