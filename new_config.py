from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # === telegram bot
    bot_secret_token: str
    bot_token: str
    bot_res_on_dup_req: bool = True
    # === these urls are used in bot webhook file
    # currently, only manual webhook setup
    # ngrok for local testing and real backend url for real server
    ngrok_url: str= ''
    backend_url: str= ''
    # === google sheet id for log
    google_sheet_id: str
    env: str = 'development'
    # === limit
    rate_limit_1_min: int = 2
    rate_limit_15_min: int = 5
    # rate_limit_ttl_seconds: int = 60
    # === download
    max_concurrent_downloads: int = 3 
    max_yt_concurrent_downloads: int = 3
    download_timeout: int = 300
    # === download limit
    delay_before_delete: int = 0 # seconds
    limit_audio_duration: int = 1860 #30mn, extra 60s for margin
    limiy_video_duration: int = 960 #15mn
    # === yt dlp
    # use relative path to cwd
    yt_dlp_cookies_path: Path = Path('./example_cookies.txt')
    yt_dlp_output_dir: Path = Path("~/.tmp") # replace with prefer dir
    # restrict_filenames: bool = True

    # --- Cache ---
    # cache_dir: Path = Path("./cache")
    # cache_clear_interval_hours: int = 6

    # === app
    environment: str = "development"  # "development" | "production"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


settings = Settings()
