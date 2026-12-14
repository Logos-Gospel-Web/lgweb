#!/bin/sh
docker compose \
    -p lgweb-preview \
    -f ./infrastructure/preview/docker-compose.yml \
    build
docker compose \
    -p lgweb-preview \
    -f ./infrastructure/preview/docker-compose.yml \
    run --rm --no-deps cron ./deploy/migrate.sh
docker compose \
    -p lgweb-preview \
    -f ./infrastructure/preview/docker-compose.yml \
    up
