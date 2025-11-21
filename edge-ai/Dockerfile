FROM python:3.10-slim

WORKDIR /app

# Install system dependencies for OpenCV and YOLO
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    wget \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Download YOLO models (optional, can be mounted as volume)
RUN mkdir -p /app/models

# Copy application code
COPY . .

# Create directories for snapshots
RUN mkdir -p /app/snapshots

# Expose any ports if needed (optional)
# EXPOSE 8080

# Run the application
CMD ["python", "src/main.py"]
