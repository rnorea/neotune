import math
import os
import time
from urllib.parse import urlsplit

from yt_dlp.utils import DownloadError


_blocked_until = 0.0


def is_youtube(url):
    host = (urlsplit(url).hostname or "").rstrip(".")
    return any(host == domain or host.endswith("." + domain)
               for domain in ("youtube.com", "youtu.be", "youtube-nocookie.com"))


class YouTubeUnavailable(Exception):
    def __init__(self, retry_after=None):
        self.retry_after = retry_after
        super().__init__("YouTube is limiting downloads. Try again later."
                         if retry_after else "YouTube denied access to this video.")


class YouTubeLog:
    # yt-dlp may only report the HTTP status in warnings before a generic error.
    rate_limited = False
    forbidden = False

    def debug(self, message):
        if not message.startswith("[debug] "):
            print(message)

    def warning(self, message):
        self.rate_limited |= "HTTP Error 429" in message
        self.forbidden |= "HTTP Error 403" in message
        print(message)

    error = warning


def check_cooldown():
    remaining = math.ceil(_blocked_until - time.monotonic())
    if remaining > 0:
        raise YouTubeUnavailable(remaining)


def youtube_options():
    check_cooldown()
    opts = {"logger": YouTubeLog(), "sleep_interval_requests": 1,
            "sleep_interval": 5, "max_sleep_interval": 10}
    if proxy := os.getenv("YOUTUBE_PROXY"):
        opts["proxy"] = proxy
    return opts


def check_access(log, error: DownloadError):
    global _blocked_until
    if log.rate_limited or "HTTP Error 429" in str(error):
        _blocked_until = time.monotonic() + 300
        raise YouTubeUnavailable(300) from error
    if log.forbidden or "HTTP Error 403" in str(error):
        raise YouTubeUnavailable() from error
