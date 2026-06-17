# ========================
# Base Image
# ========================
FROM python:3.11-slim

# ========================
# Environment Variables
# ========================
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# ========================
# Working Directory
# ========================
WORKDIR /app

# ========================
# System Dependencies
# ========================
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# ========================
# Install Python Dependencies
# ========================
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ========================
# Copy Application Code
# ========================
COPY app.py .
COPY index.html .

# ========================
# PDF Mount Point
# Place your PDF at: ./pdfs/MedBridge FYP2 REPORT_Final.pdf
# and run: docker run -v $(pwd)/pdfs:/app/pdfs ...
# ========================
RUN mkdir -p /app/pdfs

# ========================
# Expose Port
# ========================
EXPOSE 8000

# ========================
# Run the Application
# ========================
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
