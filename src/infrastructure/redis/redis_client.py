from infrastructure.general.settings import settings
# import redis
#Localy
# redis_client = redis.Redis(
#     host=settings.REDIS_HOST,
#     port=settings.REDIS_PORT,
#     db=0,
#     decode_responses=True
# )


#Upstash
from upstash_redis import Redis
from infrastructure.general.settings import settings

# بيانات الاتصال من البيئة
REDIS_URL = settings.UPSTASH_REDIS_REST_URL
REDIS_TOKEN = settings.UPSTASH_REDIS_REST_TOKEN

redis_client = Redis(url=REDIS_URL, token=REDIS_TOKEN)

