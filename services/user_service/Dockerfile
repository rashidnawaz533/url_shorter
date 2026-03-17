# services/user_service/Dockerfile
FROM python:3.11

# Set working directory inside container
WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy only app code
COPY ./app /app/app

# Ensure Python recognizes app as a package
ENV PYTHONPATH=/app

# Run Uvicorn with correct module path
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8002", "--reload"]