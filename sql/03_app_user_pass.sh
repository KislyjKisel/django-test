#!/usr/bin/env bash
set -euo pipefail

if [[ -n "${APP_DB_PASSWORD_FILE:-}" ]]; then
  APP_DB_PASSWORD=$(<"$APP_DB_PASSWORD_FILE")
fi

if [[ -z "${APP_DB_PASSWORD:-}" ]]; then
  echo "APP_DB_PASSWORD was not set" >& 2
  exit 1
fi

psql \
  -v ON_ERROR_STOP=1 \
  --username "postgres" \
  --dbname "app_db" \
  -v app_pass="$APP_DB_PASSWORD" <<< 'ALTER ROLE "app_user" WITH LOGIN PASSWORD :'\''app_pass'\'';'
