#!/bin/sh
docker compose \
    -p lgweb-preview \
    -f ./infrastructure/preview/docker-compose.yml \
    down --rmi all
