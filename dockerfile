FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml ./

RUN pip install --upgrade pip
RUN pip install --no-cache-dir \
    beautifulsoup4>=4.14.3 \
    faker>=40.15.0 \
    pandas>=3.0.2 \
    "psycopg[binary]>=3.3.4" \
    python-dotenv>=1.2.2 \
    requests>=2.34.0 \
    sqlalchemy>=2.0.49

COPY . .

RUN chmod +x /app/entrypoint.sh

ENTRYPOINT ["/app/entrypoint.sh"]
