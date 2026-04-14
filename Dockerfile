FROM python:3.13-slim

WORKDIR /app

# Install dependencies
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY backend/ ./backend/
COPY frontend/ ./frontend/
COPY setup_combined_index.py ./

# Expose ports: agent server (PORT env or 8080) + events server (8091)
EXPOSE 8080 8091

# Set default port for Container Apps
ENV PORT=8080

# Run the agent server
CMD ["python", "backend/main.py"]
