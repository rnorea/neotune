import time
import hashlib
import json
import threading
from cachetools import TTLCache

# How long to remember a request fingerprint before allowing it again.
# Keep this short — it's meant to catch accidental duplicate submits
# (double-clicks, client retries), not block legitimate repeat actions.
DEDUPE_WINDOW_SECONDS = 300

dedupe_cache = TTLCache(maxsize=10_000, ttl=DEDUPE_WINDOW_SECONDS)
_lock = threading.Lock()


def make_fingerprint(identifier: str, format_type: str, url: str) -> str:
    """
    Build a stable hash representing 'this exact action, by this user'.
    sort_keys=True ensures the same payload always hashes the same way
    regardless of key order.
    """
    raw = f"{identifier}:{format_type}:{url}"
    return hashlib.sha256(raw.encode()).hexdigest()


def is_duplicate(fingerprint: str) -> bool:
    """
    Returns True if this exact request was already seen within the window
    (and should be rejected/ignored). Returns False and records it if new.
    """
    with _lock:
        if fingerprint in dedupe_cache:
            return True
        dedupe_cache[fingerprint] = time.time()
        return False

def is_duplicate_req(identifier: str, format_type: str, url: str):
    fingerprint = make_fingerprint(identifier, format_type, url)
    return is_duplicate(fingerprint)

def handle_request(identifier: str, format_type: str, url: str, action_fn, *args, **kwargs):
    """
    Wrap any action with dedupe protection.
    action_fn is only called if this isn't a duplicate within the window.
    """
    fingerprint = make_fingerprint(identifier, format_type, url)

    if is_duplicate(fingerprint):
        return {"status": "duplicate_ignored"}

    result = action_fn(*args, **kwargs)
    return {"status": "ok", "result": result}