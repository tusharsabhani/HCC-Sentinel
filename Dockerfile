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

# Define volumes for external access
VOLUME ["/app/input", "/app/out"]

# Set the entrypoint to the main processing script
ENTRYPOINT ["poetry", "run", "python", "src/main.py"]
