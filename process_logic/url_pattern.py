import re

RAW_PATTERNS = {
    "youtube": r"(?:youtube\.com\/(?:[^\/]+\/.+\/|(?:v|e(?:mbed)?)\/|.*[?&]v=)|youtu\.be\/)([^\"&?/\s]{11})",
    "tiktok": r"(?:tiktok\.com\/@[\w.-]+\/video\/)(\d+)",
    "instagram": r"(?:instagram\.com\/(?:p|reel)\/)([^/?#&]+)",
    "x_twitter": r"(?:twitter\.com|x\.com)\/\w+\/status\/(\d+)",
    "facebook": r"(?:facebook\.com\/(?:video\.php\?v=|watch\/\?v=|\w+\/videos\/))(\d+)",
    "twitch_clip": r"(?:clips\.twitch\.tv\/|twitch\.tv\/\w+\/clip\/)([\w-]+)",
    "twitch_vod": r"twitch\.tv\/videos\/(\d+)",
    "reddit": r"reddit\.com\/r\/\w+\/comments\/([\w]+)"
}

# 2. Correct way to compile into a dictionary
COMPILED_PATTERNS = {platform: re.compile(regex_str) for platform, regex_str in RAW_PATTERNS.items()}

def extract_video_id(url: str) -> dict:
    for platform, pattern in COMPILED_PATTERNS.items():
        match = re.search(pattern, url)
        if match:
            return {
                "platform": platform,
                "id": match.group(1)
            }
            
    return {
        "platform": "unknown",
        "id": None
    }

def get_id(url, format_type):
    plateform, url_id = extract_video_id(url)
    if url_id:
        return f'{plateform}-{format_type}-{url_id}'

def get_unique_id(url, format_type):
    url_platform = 'unknown'
    url_id = None
    for platform, pattern in COMPILED_PATTERNS.items():
        match = re.search(pattern, url)
        if match:
          url_platform = platform
          url_id = match.group(1)
    if url_id:
        return f'{url_platform}-{format_type}-{url_id}'
    
# --- Expanded Test Cases ---
if __name__ == "__main__":
    urls = [
        "https://x.com/NASA/status/1758219485720125821",
        "https://twitter.com/User/status/1234567890123456789?s=20",
        "https://www.facebook.com/watch/?v=987654321098765",
        "https://www.facebook.com/username/videos/112233445566778/",
        "https://clips.twitch.tv/FunPoisedGiraffeGingerPower-KDy2fw",
        "https://www.twitch.tv/videos/2147483647",
        "https://www.reddit.com/r/funny/comments/1asdfgh/funny_title_here/"
    ]
    
    for url in urls:
        print(get_unique_id(url, 'mp3'))