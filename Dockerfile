# Use an official Python runtime as a parent image
FROM python:3.12-slim

# Set the working directory in the container
WORKDIR /app

# Install system dependencies needed for Poetry and some libraries
RUN apt-get update && apt-get install -y \
    curl \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Poetry
RUN curl -sSL https://install.python-poetry.org | python3 -
ENV PATH="/root/.local/bin:$PATH"

# Copy only the dependency files to leverage Docker cache
COPY pyproject.toml poetry.lock* /app/

# Config Poetry and install dependencies
RUN poetry config virtualenvs.create false \
    && poetry install --no-interaction --no-ansi --no-root

# Copy the rest of the application code
COPY . /app/

# Create output directory
RUN mkdir -p /app/out

# Expose port for Cloud Run / Local Testing
EXPOSE 8080

# Default entrypoint runs the API server
# Usage: docker run -p 8080:8080 -e GOOGLE_API_KEY=...
ENTRYPOINT ["uvicorn", "api.process:app", "--host", "0.0.0.0", "--port", "8080"]
