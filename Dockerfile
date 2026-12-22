FROM python:3.11-slim

ENV PIP_ROOT_USER_ACTION=ignore
ENV PYTHONUNBUFFERED=1
ENV DENO_INSTALL=/usr/local/deno
ENV PATH="/usr/local/deno/bin:${PATH}"

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    unzip \
    ffmpeg \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Install Deno
RUN curl -fsSL https://deno.land/install.sh | sh

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .

RUN python -m pip install --no-cache-dir --upgrade pip && \
    python -m pip install --no-cache-dir -r requirements.txt

# Install latest nightly yt-dlp
RUN python -m pip install --no-cache-dir \
    --upgrade --pre "yt-dlp[default]"

# Verify installed dependencies
RUN python --version && \
    deno --version && \
    yt-dlp --version && \
    ffmpeg -version && \
    python -m pip show yt-dlp-ejs && \
    python -m pip check

COPY . .

EXPOSE 8000

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
