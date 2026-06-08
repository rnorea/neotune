# Start with a clean Python base image
FROM python:3.11-slim

# Set the environment variable to silence the pip root warning
ENV PIP_ROOT_USER_ACTION=ignore

# Install system dependencies (Adding 'unzip' for Deno and 'curl/ffmpeg' for yt-dlp)
RUN apt-get update && apt-get install -y \
    curl \
    unzip \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Install Deno globally
RUN curl -fsSL https://deno.land/x/install/install.sh | sh

# Make sure Docker and yt-dlp can find the deno binary
ENV PATH="/root/.deno/bin:$PATH"

# Test that Deno is installed successfully right here in the build logs
RUN deno --version

# Set the working directory inside the container
WORKDIR /app

# Copy and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir "yt-dlp[default]" yt-dlp-ejs

# Copy the rest of your application code into /app
COPY . .

# Inform Docker that the container listens on port 8000

# Start your FastAPI application using Uvicorn
# CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]