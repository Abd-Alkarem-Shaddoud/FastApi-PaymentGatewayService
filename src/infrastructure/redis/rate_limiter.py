import time
from fastapi import HTTPException, Request
from src.infrastructure.redis.redis_client import redis_client #type:ignore

RATE_LIMIT = 5
WINDOW = 60  # seconds

def check_rate_limit(identifier: str):
    """
    تنفيذ rate limiting بطريقة atomic باستخدام key واحد لكل window
    """
    key = f"rate_limit:{identifier}"
    count = redis_client.incr(key)

    if count == 1:
        # تحديد TTL لأول أمر فقط
        redis_client.expire(key, WINDOW)

    if count > RATE_LIMIT:
        raise HTTPException(status_code=429, detail="Too many requests")

def check_login_rate_limit(request: Request, email: str):
    """
    rate limiting بناءً على IP + email
    """
    ip = request.client.host
    identifier = f"{ip}:{email}"
    check_rate_limit(identifier)