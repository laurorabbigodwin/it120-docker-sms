# ---- Image for the Django SMS application ----
FROM python:3.12-slim

# Don't write .pyc files; flush logs immediately so `docker logs` shows them live
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies first so Docker can cache this layer
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application source
COPY . .
# Strip Windows (CRLF) line endings if present, then make the script executable
RUN sed -i "s/\r$//" /app/entrypoint.sh && chmod +x /app/entrypoint.sh

# Run as a non-root user
RUN useradd --create-home appuser && chown -R appuser /app
USER appuser

EXPOSE 8000
ENTRYPOINT ["/app/entrypoint.sh"]
