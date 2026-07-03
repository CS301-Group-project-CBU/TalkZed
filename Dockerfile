FROM python:3.12-slim

WORKDIR /app

# Build context is the workspace root (set in docker-compose.yml)
COPY python-nlp/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Bake in generated dictionary JSON so the image is self-contained
COPY data /app/data

COPY python-nlp/app app/

ENV DICTIONARY_DATA_DIR=/app/data

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
