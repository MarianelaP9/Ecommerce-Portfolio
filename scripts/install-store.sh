#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
[ -f .env ] || python3 scripts/init_env.py
docker compose config --quiet
docker compose up -d --build --wait --wait-timeout 300
if [ "${1:-}" = "--demo" ]; then
  docker compose exec backend python manage.py seed_demo
else
  docker compose exec backend python manage.py createsuperuser
  printf 'Administrator username: '; read -r owner
  printf 'Business name: '; read -r business
  docker compose exec backend python manage.py configure_store --owner "$owner" --name "$business"
fi
docker compose exec backend python manage.py check
