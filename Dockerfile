# Start with a clean Python base image
FROM python:3.11-slim

# Install curl (needed to pull the Node.js installation script)
RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

# Install Node.js 20 globally (provides the 'node' runtime executable for yt-dlp)
# Replace the node block with this to use Deno instead
RUN curl -fsSL https://deno.land/x/install/install.sh | sh
ENV PATH="/root/.deno/bin:$PATH"

RUN deno --version
# Set the working directory inside the container
WORKDIR /app

# Copy and install Python dependencies (make sure yt-dlp and yt-dlp-ejs are in your requirements.txt)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of your FastAPI application code into /app
COPY . .

# Inform Docker that the container listens on port 8000
EXPOSE 8000

# Start your FastAPI application using Uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]