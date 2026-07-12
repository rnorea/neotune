import time
import threading
from cachetools import TTLCache

# Limit 1: 2 requests per 60s
LIMIT_REQ_1 = 2
LIMIT_DURATION_1 = 60

# Limit 2: 5 requests per 15 minutes
LIMIT_REQ_2 = 5
LIMIT_DURATION_2 = 15 * 60  # 900s

#for v1, v2
# request_log = dict()

#for v3
request_log = TTLCache(maxsize=100, ttl=LIMIT_DURATION_2)
_lock = threading.Lock()

def clear_req_log():
    request_log.clear()
    return True
    
# v1, memory leaks
def is_rate_limited_1(identifier: str) -> bool:
    now = time.time()

    history = request_log.get(identifier, [])

    # Clean up beyond the longest window (no point keeping older than 15min)
    request_log[identifier] = [t for t in history if now - t < LIMIT_DURATION_2]

    recent_1min  = [t for t in request_log[identifier] if now - t < LIMIT_DURATION_1]
    recent_15min = request_log[identifier]

    WINDOWS = [
        ('1', recent_1min, LIMIT_REQ_1),
        ('15', recent_15min, LIMIT_REQ_2)
    ]

    limit = {name: len(recent) >= req for name, recent, req in WINDOWS}
    limit['status'] = any(limit.values())
        
    if not limit.get('status'):
        request_log[identifier].append(now)
    return {'limit': limit}

#v2, reduce the leak
def is_rate_limited_2(identifier: str) -> dict:
    now = time.time()

    history = request_log.get(identifier, [])

    # Clean up beyond the longest window (no point keeping older than 15min)
    cleaned = [t for t in history if now - t < LIMIT_DURATION_2]

    recent_1min  = [t for t in cleaned if now - t < LIMIT_DURATION_1]
    recent_15min = cleaned

    WINDOWS = [
        ('1', recent_1min, LIMIT_REQ_1),
        ('15', recent_15min, LIMIT_REQ_2)
    ]

    limit = {name: len(recent) >= req for name, recent, req in WINDOWS}
    limit['status'] = any(limit.values())

    if not limit['status']:
        cleaned.append(now)

    if cleaned:
        request_log[identifier] = cleaned
    else:
        request_log.pop(identifier, None)

    return {'limit': limit}

# v3
def is_rate_limited(identifier: str) -> dict:
    now = time.time()
    with _lock:
        history = request_log.get(identifier, [])
        cleaned = [t for t in history if now - t < LIMIT_DURATION_2]
        recent_1min = [t for t in cleaned if now - t < LIMIT_DURATION_1]

        limit = {
            '1': len(recent_1min) >= LIMIT_REQ_1,
            '15': len(cleaned) >= LIMIT_REQ_2
        }
        limit['status'] = any(limit.values())

        if not limit['status']:
            cleaned.append(now)

        request_log[identifier] = cleaned

    return {'limit': limit}

