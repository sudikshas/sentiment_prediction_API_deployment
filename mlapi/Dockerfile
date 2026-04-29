#Multi-stage Dockerfile for FastAPI Lab Assignment
# Dockerfile
## Stage 1: Build stage
FROM python:3.13-slim as builder

WORKDIR /app
# Install system dependencies needed for building and installing poetry
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    libffi-dev \
    && rm -rf /var/lib/apt/lists/*

#install poetry
ENV POETRY_HOME=/opt/poetry
ENV POETRY_VERSION=2.1.4
ENV PATH=${POETRY_HOME}/bin:$PATH
RUN curl -sSL https://install.python-poetry.org | python3 -
# ENV PATH /root/.poetry/bin:$PATH
# ENV PATH /root/.local/bin:$PATH

# WORKDIR /app
# COPY pyproject.toml poetry.lock ./

#create a virtual env and install packages ithe env
RUN python -m venv --copies ./venv
COPY pyproject.toml poetry.lock ./
RUN . ./venv/bin/activate && poetry install --only main --no-root


## Stage 2: Beginning of Runtime stage (final image)
# Remember to use the same python version and the same base distro as the venv image
FROM python:3.13-slim as runner
WORKDIR /app

#copy only what is needed from the builder stage
COPY --from=builder /app/venv /app/venv/
ENV PATH=/app/venv/bin:$PATH

#copy my code
COPY src/ ./src

# Copy the trained model
#COPY model_pipeline.pkl ./
COPY distilbert-base-uncased-finetuned-sst2/ ./distilbert-base-uncased-finetuned-sst2/

# Add healthcheck
# HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
#     CMD curl -f http://localhost:8000/lab/health || exit 1

#CMD ["which", "python"]
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]