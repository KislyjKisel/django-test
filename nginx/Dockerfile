FROM nginx:1.31-alpine AS nginx

COPY --from=app /app/static /usr/share/nginx/html
COPY ./templates/default.conf.template /etc/nginx/templates/default.conf.template
