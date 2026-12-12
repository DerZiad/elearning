FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DJANGO_SETTINGS_MODULE=config.settings

WORKDIR /app

# 1. Dependencies (cached as long as pyproject.toml does not change)
COPY pyproject.toml README.md ./
RUN pip install .

# 2. Source code + static files
COPY . .
RUN python manage.py collectstatic --noinput -v0 \
 && sed -i 's/\r$//' docker/entrypoint.sh \
 && useradd --create-home --uid 1000 app \
 && chown -R app:app /app
USER app

EXPOSE 8000
ENTRYPOINT ["sh", "/app/docker/entrypoint.sh"]
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3", "--access-logfile", "-"]
