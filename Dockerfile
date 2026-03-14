FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app
COPY tg_archive.py .

# Create data dir
RUN mkdir -p /data

ENV DOWNLOAD_PATH=/data/files \
    METADATA_FILE=/data/metadata.json \
    PROGRESS_FILE=/data/progress.json \
    SESSION_PATH=/data/session

CMD ["python", "tg_archive.py"]
