# syntax=docker/dockerfile:1.21

# ========================================

FROM alpine:3.23.8 AS compiler

WORKDIR /assets

RUN apk add --no-cache 'nodejs' 'npm'

COPY assets/package*.json /assets/

RUN npm ci --omit=dev

COPY assets /assets/

ARG NAV_THRESHOLD

RUN npx rspack --mode=production --env output=/compiled --env navThreshold=$NAV_THRESHOLD

# ========================================

FROM alpine:3.23.8 AS base

WORKDIR /lgweb

ENV TZ=Asia/Hong_Kong

RUN apk add --no-cache 'abiword' 'abiword-plugin-openxml' 'build-base' 'gettext' 'python3' 'py3-pip' 'tzdata' &&\
    ln -sf /usr/bin/python3 /usr/bin/python &&\
    ln -sf /usr/bin/pip3 /usr/bin/pip &&\
    pip install gunicorn --break-system-packages

COPY requirements.txt /lgweb/

RUN pip install -r requirements.txt --break-system-packages &&\
    rm requirements.txt &&\
    apk del 'build-base' 'py3-pip'

ENV MODE=production
ENV DB_ROOT=/db/db.sqlite3
ENV CONTACT_DB_ROOT=/db/contact.sqlite3
ENV ERROR_LOG_FILE=/reports/error.log

# ========================================

FROM base AS preprocessor

# Unset the variable to prevent logging
ENV ERROR_LOG_FILE=
ENV STATIC_ROOT=/static

RUN apk add --no-cache 'cairo'

COPY --parents \
    --exclude=apps/content/migrations/ \
    --exclude=apps/ops/management/ \
    --exclude=apps/search/management/ \
    manage.py scripts/prerender.py project locales apps packages web /lgweb/

RUN python manage.py collectstatic --no-input &&\
    python manage.py compilemessages &&\
    rm -rf /lgweb/web/static

COPY --from=compiler /compiled/manifest.json /manifest.json

RUN python scripts/prerender.py --template-dir=/lgweb/web/templates --favicon-dir=/prerendered --manifest=/manifest.json &&\
    rm -f /lgweb/scripts/prerender.py &&\
    rm -rf /lgweb/web/templates/favicons

# ========================================

FROM base AS main

COPY --from=preprocessor /lgweb /lgweb

CMD [ "gunicorn", "--bind", "0.0.0.0:8000", "project.wsgi:application",  "--capture-output", "--log-level", "info", "--access-logfile", "-", "--error-logfile", "-" ]

# ========================================

FROM base AS cron

COPY --chmod=600 deploy/crontab /etc/crontabs/root
COPY --chmod=700 deploy/run_management_command.sh /cron
COPY --from=preprocessor /lgweb /lgweb
COPY --parents apps/content/migrations /lgweb/
COPY --parents apps/ops/management apps/search/management /lgweb/
COPY --parents --chmod=700 deploy/migrate.sh /lgweb/

CMD [ "crond", "-f", "-d", "6" ]

# ========================================

FROM caddy:2.11-alpine AS server

ENV CACHE_CONTROL='max-age=3600'

COPY deploy/Caddyfile /etc/caddy/Caddyfile
COPY public /public
COPY --from=preprocessor /static /public/static
COPY --from=preprocessor /prerendered /public
COPY --from=compiler --exclude=manifest.json /compiled /public
