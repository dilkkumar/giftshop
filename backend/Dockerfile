FROM python:3.11-slim

WORKDIR /app
COPY . /app

RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8000

# Use gunicorn in container for better handling
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "app:app", "--workers", "2"]
