FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1     PYTHONUNBUFFERED=1  PYTHONFAULTHANDLER=1   PYTHONDEVMODE=1


WORKDIR /app

# Firebird client library (libfbclient.so) required by many client bindings
RUN apt-get update && apt-get install -y --no-install-recommends \
    libfbclient2 \
    ca-certificates \
  && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir -U pip setuptools wheel debugpy ipdb

COPY pyproject.toml README.md /app/
COPY src /app/src
RUN pip install --no-cache-dir .

# Debug: слушаем на порту 5678
EXPOSE 5678

ENTRYPOINT ["report-platform"]
CMD ["--help"]

