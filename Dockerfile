FROM python:3.13-slim
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY tests ./tests

# The pipeline passes in the commit id, shown by /health
ARG APP_VERSION=local
ENV APP_VERSION=$APP_VERSION

# Render sets PORT; 8000 is used otherwise
CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
