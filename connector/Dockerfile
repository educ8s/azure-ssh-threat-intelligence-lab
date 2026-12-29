FROM python:3.12-slim

WORKDIR /app

# Dependencies first: Docker reuses this layer until requirements.txt changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Named files only, so nothing unexpected ends up in the image.
COPY main.py log_analytics.py ./

# Run as an unprivileged user instead of root.
USER 10001

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
