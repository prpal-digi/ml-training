
import redis
from ..config.settings import REDIS_HOST, REDIS_PORT

_r = None

def get_redis_client():
    global _r
    if _r is None:
        _r = redis.StrictRedis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
    return _r

def load_session_history(user_id: str):
    client = get_redis_client()
    key = f"session:{user_id}"
    data = client.get(key)
    if not data:
        return {}
    try:
        import json
        return json.loads(data)
    except Exception:
        return {}
