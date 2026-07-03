import time

# Limit 1: 2 requests per 60s
LIMIT_REQ_1 = 2
LIMIT_DURATION_1 = 60

# Limit 2: 5 requests per 15 minutes
LIMIT_REQ_2 = 5
LIMIT_DURATION_2 = 15 * 60  # 900s

request_log = dict()

def is_rate_limited(identifier: str) -> bool:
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