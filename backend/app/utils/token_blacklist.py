from datetime import datetime, timezone
import logging

from redis import RedisError

from app.db.redis import get_redis

logger = logging.getLogger("app")

TOKEN_BLACKLIST_PREFIX = "token:blacklist:"

def get_blacklist_key(jti: str) -> str:
    return f"{TOKEN_BLACKLIST_PREFIX}{jti}"

def add_token_to_blacklist(jti: str, exp: int) -> None:
    now = datetime.now(timezone.utc)
    expire_time = datetime.fromtimestamp(exp, tz=timezone.utc)
    ttl = int((expire_time - now).total_seconds())

    if ttl <= 0:
        return 
    
    try:
        get_redis().setex(
            name=get_blacklist_key(jti),
            time=ttl,
            value="1",
        )
    except RedisError:
        logger.warning("Redis 不可用, token写入黑名单失败(jti=%s)", jti)

def is_token_blacklisted(jti: str | None) -> bool:
    if not jti:
        return False
    
    try:
        return get_redis().exists(get_blacklist_key(jti)) == 1
    except RedisError:
        logger.warning("Redis 不可用,跳过黑名单检查(jti=%s)", jti)
        return False