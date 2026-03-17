# services/auth_service/Dockerfile
FROM python:3.11

# Set working directory inside container
WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy only app code
COPY ./app /app/app

# Set environment variable for Python to recognize the package
ENV PYTHONPATH=/app

# Run uvicorn with correct module path
# auth_service/Dockerfile
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001", "--reload"]