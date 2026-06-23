FROM python:3.11-slim

WORKDIR /app

# Use opencv-python-headless to avoid heavy GUI dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY generate_hitbox.py .

ENTRYPOINT ["python", "generate_hitbox.py"]