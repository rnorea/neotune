# config.py
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path


class Settings(BaseSettings):
    # --- Telegram Bot ---
    secret_token: str
    bot_token: str
    # telegram_webhook_url: str | None = None  # set only in prod (VPS), None for local polling
    ngrok_url: str
    backend_url: str

    google_sheet_id: str
    env: str = 'development'
    # --- Rate limiting / dedup ---
    response_on_duplicate_req: bool = True

    rate_limit_per_min: int = 2
    rate_limit_per_15_min: int = 5
    # rate_limit_ttl_seconds: int = 60
    max_concurrent_downloads: int = 3  # feeds your asyncio.Semaphore

    
    delay_before_delete: int = 300 # seconds
    limit_audio_duration: int = 1800 #3600 
    limiy_video_duration: int = 960 # up to 15mn #1800
    max_concurrent_download: int = 3
    download_timeout: int = 300

    # --- yt-dlp ---
    # yt_dlp_cookies_path: Path | None = None
    # yt_dlp_output_dir: Path = Path("./downloads")
    # restrict_filenames: bool = True

    # --- Cache ---
    cache_dir: Path = Path("./cache")
    cache_clear_interval_hours: int = 6

    # --- App ---
    environment: str = "development"  # "development" | "production"
    debug: bool = True

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",  # ignore unknown env vars instead of erroring
    )


settings = Settings()
