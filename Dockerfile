FROM python:3.14-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_DEFAULT_TIMEOUT=120
ENV PIP_RETRIES=10
ENV PIP_DISABLE_PIP_VERSION_CHECK=1

# Install dependencies
COPY requirements.txt .

RUN python -m pip install \
    --no-cache-dir \
    --timeout 120 \
    --retries 10 \
    -r requirements.txt

# Copy project components
COPY backend/ backend/
COPY frontend/ frontend/
COPY datasets/ datasets/
COPY generated_tests/ generated_tests/
COPY tests/ tests/
COPY benchmarks/ benchmarks/
COPY database/ database/

EXPOSE 5050

# Start Flask application
CMD ["python", "-m", "flask", "--app", "backend.app", "run", "--host=0.0.0.0", "--port=5050"]