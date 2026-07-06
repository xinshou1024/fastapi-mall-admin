
from contextlib import contextmanager
import time
from typing import Iterator
import uuid

from app.db.redis import get_redis
from app.core.exceptions import LockAcquireException

CACHE_PREFIX = "shop:"

_RELEASE_LOCK_SCRIPT = """
if redis.call("GET", KEYS[1]) == ARGV[1] then
    return redis.call("DEL", KEYS[1])
else
    return 0
end
"""

def _build_key(key: str) -> str:
    return key if key.startswith(CACHE_PREFIX) else f"{CACHE_PREFIX}{key}"


def acquire_lock(
        key: str,
        expire: int = 10,
        wait_timeout: float = 0,
        retry_interval: float = 0.05,
) -> str | None:
    """
    获取Redis锁

    :param key: 锁key, 比如lock:order:1
    :param expire: 锁自动过期时间,单位秒
    :param wait_timeout: 等待获取锁的最长时间, 0表示不等待
    :param retry_interval: 重试间隔,单位秒
    :return: 获取成功返回token,失败返回None
    """
    r = get_redis()
    lock_key = _build_key(key)
    token = str(uuid.uuid4())
    
    deadline = time.monotonic() + wait_timeout

    while True:
        locked = r.set(
            lock_key,
            token,
            nx=True,
            ex=expire,
        )

        if locked:
            return token
        
        if wait_timeout <= 0 or time.monotonic() >= deadline:
            return None
        
        time.sleep(retry_interval)


def release_lock(key: str, token: str) -> bool:
    """
    释放Redis锁,只释放自己的锁
    """
    r = get_redis()
    lock_key = _build_key(key)

    result = r.eval(
        _RELEASE_LOCK_SCRIPT,
        1,
        lock_key,
        token,
    )

    return result == 1

# 封装成上下文管理器
@contextmanager
def redis_lock(
        key: str,
        expire: int = 10,
        wait_timeout: float = 3,
        retry_interval: float = 0.05,
) -> Iterator[None]:
    """
    Redis 分布式锁上下文管理器
    用法:
    with redis_lock("lock:order:1"):
        do_something()
    """
    token = acquire_lock(
        key=key,
        expire=expire,
        wait_timeout=wait_timeout,
        retry_interval=retry_interval,
    )

    if token is None:
        raise LockAcquireException(f"获取Redis锁失败: {key}")
    
    try:
        yield
    finally:
        release_lock(key, token)