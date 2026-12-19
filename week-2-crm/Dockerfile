# Application image. Python 3.14 base, pinned as approved.

FROM node:22-slim AS assets
WORKDIR /build
COPY package.json package-lock.json ./
RUN npm ci --omit=dev && mkdir -p /out && cp node_modules/@alpinejs/csp/dist/cdn.min.js /out/alpine.js

FROM python:3.14-slim AS app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1
WORKDIR /app

COPY requirements.txt ./
RUN pip install -r requirements.txt

COPY . .
COPY --from=assets /out/alpine.js static/vendor/alpine.js

# collectstatic needs settings to load; these build-only values are fake and never used at run time.
RUN DJANGO_SECRET_KEY=build-only-fake-key \
    POSTGRES_DB=build POSTGRES_USER=build POSTGRES_PASSWORD=build \
    python manage.py collectstatic --noinput

RUN useradd --create-home --uid 1000 app && chown -R app /app
USER app

EXPOSE 8000
