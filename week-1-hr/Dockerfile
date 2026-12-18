FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /srv

COPY requirements.txt ./
RUN pip install --no-cache-dir --require-hashes -r requirements.txt

COPY app/ app/

RUN useradd --create-home --uid 10001 appuser \
    && mkdir -p /data/private /srv/build/static \
    && chown -R appuser /data/private /srv/build

USER appuser

EXPOSE 8000

CMD ["sh", "app/entrypoint.sh"]
