from src.infrastructure.redis.redis_client import redis_client
from datetime import datetime, timezone

BLACKLIST_PREFIX = "bl:"


# ================= ADD TO BLACKLIST =================
def blacklist_token(jti: str, exp_timestamp: int):
    """
    إضافة التوكن إلى blacklist حتى وقت انتهائه (TTL ديناميكي)
    """

    now = int(datetime.now(timezone.utc).timestamp())
    ttl = exp_timestamp - now

    # إذا التوكن منتهي أصلاً لا نخزنه
    if ttl <= 0:
        return

    key = f"{BLACKLIST_PREFIX}{jti}"
    redis_client.setex(key, ttl, 1)


# ================= CHECK BLACKLIST =================
def is_blacklisted(jti: str) -> bool:
    """
    التحقق إذا التوكن موجود في blacklist
    """

    key = f"{BLACKLIST_PREFIX}{jti}"
    return redis_client.exists(key) == 1