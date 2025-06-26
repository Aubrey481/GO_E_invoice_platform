# Use Python base image
FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Copy project files
COPY . .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Create SQLite DB folder
RUN mkdir -p ./data

# Expose port and run app
EXPOSE 5000
CMD ["python", "run.py"]
