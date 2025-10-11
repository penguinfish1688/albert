# Minimal Dockerfile for the albert coding agent project
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /albert

# Copy only requirements first for better caching
COPY requirements.txt ./

RUN pip install --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# Copy the rest of the project
COPY . .

# Ensure package imports work
ENV PYTHONPATH=/albert

