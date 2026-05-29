FROM python:3.11-slim

# 1. Install system tools and ffmpeg (needed to merge high-quality video+audio streams)
RUN apt-get update && apt-get install -y \
    curl \
    unzip \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# 2. Install Deno (The recommended JS runtime for modern yt-dlp challenges)
RUN curl -fsSL https://deno.land/x/install/install.sh | sh
ENV DENO_INSTALL="/root/.deno"
ENV PATH="$DENO_INSTALL/bin:$PATH"

WORKDIR /app

COPY requirements.txt .

# 3. Install dependencies from requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# 4. Bind dynamically to Render's assigned port using shell form
CMD uvicorn server5:app --host 0.0.0.0 --port $PORT