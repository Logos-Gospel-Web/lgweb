#!/bin/sh
docker compose \
    -p lgweb-preview \
    -f ./infrastructure/preview/docker-compose.yml \
    build
docker compose \
    -p lgweb-preview \
    -f ./infrastructure/preview/docker-compose.yml \
    run --rm --no-deps cron ./server/migrations
docker compose \
    -p lgweb-preview \
    -f ./infrastructure/preview/docker-compose.yml \
    up
