import asyncio
import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient
from yt_dlp.utils import DownloadError
from process_logic import youtube


class YouTubeTests(unittest.TestCase):
    def test_render_errors(self):
        # Avoid starting Telegram or opening the Google spreadsheet.
        with patch.dict(sys.modules, {"bot.bot_main": MagicMock(), "database.sheet_log": MagicMock()}):
            from app.main import app

            app.state.download_semaphore = asyncio.Semaphore(1)
            app.state.yt_semaphore = asyncio.Semaphore(1)
            app.state.last_download_platform = None
            client = TestClient(app)
            payload = dict(url="https://youtu.be/YjMujo4y394", media_type="audio", format_type="mp3")

            def request(device):
                return client.post("/api/process", json=payload, headers={"X-Device-ID": device})

            statuses = [429, 403]

            def fail(opts):
                self.assertNotIn("cookiefile", opts)
                self.assertEqual(opts["proxy"], "http://proxy.invalid")
                for status in statuses:
                    opts["logger"].warning(f"Unable to download webpage: HTTP Error {status}")
                raise DownloadError("Failed to extract any player response")

            with (tempfile.TemporaryDirectory() as root,
                  patch.dict(os.environ, YOUTUBE_USE_COOKIES="false", YOUTUBE_PROXY="http://proxy.invalid"),
                  patch("os.path.expanduser", return_value=os.path.join(root, "download")),
                  patch("yt_dlp.YoutubeDL", side_effect=fail) as downloader,
                  patch("asyncio.sleep"), patch.object(youtube, "_blocked_until", 0)):
                first = request("first")
                self.assertEqual(first.status_code, 503)
                self.assertEqual(first.headers["Retry-After"], "300")
                self.assertEqual(request("second").status_code, 503)
                downloader.assert_called_once()
                youtube._blocked_until = 0
                statuses.remove(429)
                self.assertEqual(request("third").status_code, 502)
                self.assertEqual(os.listdir(root), [])

    def test_hosts(self):
        self.assertTrue(youtube.is_youtube("https://www.youtube.com/shorts/YjMujo4y394"))
        self.assertFalse(youtube.is_youtube("https://example.org/?link=youtu.be/YjMujo4y394"))
