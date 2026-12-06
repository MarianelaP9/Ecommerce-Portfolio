# Despliegue

Esta entrega no despliega ni contrata servicios. Revisa el alcance del permiso comunicado en `DERECHOS_Y_BRANDING.md` y los requisitos de `REQUISITOS_PRODUCCION.md`.

```powershell
python scripts/init_env.py --production --name cliente_unico
# Editar deploy/.env: dominio real, correo y configuración del cliente.
docker compose --env-file deploy/.env -f deploy/docker-compose.prod.yml config --quiet
docker compose --env-file deploy/.env -f deploy/docker-compose.prod.yml up -d --build --wait --wait-timeout 300
docker compose --env-file deploy/.env -f deploy/docker-compose.prod.yml exec backend python manage.py check --deploy
docker compose --env-file deploy/.env -f deploy/docker-compose.prod.yml exec backend python manage.py createsuperuser
docker compose --env-file deploy/.env -f deploy/docker-compose.prod.yml exec backend python manage.py configure_store --owner MI_USUARIO --name "Mi negocio"
```

Genera configuración distinta para cada cliente. Los puertos 80/443 pertenecen a Caddy; PostgreSQL, MongoDB y el backend permanecen internos. No existe Mailpit en producción. Caddy sirve la compilación de Vite y termina HTTPS; Gunicorn ejecuta Django. Sus volúmenes multimedia y static son persistentes. El código valida secretos, hosts, orígenes HTTPS, clave Fernet y ausencia de logística simulada cuando DEBUG=0.

Configura DNS y certificados para el dominio real antes de aceptar tráfico. Revisa CORS/CSRF, HTTPS, límites de carga, monitoreo, actualizaciones, respaldos y recuperación en un entorno de ensayo. El despliegue de producción no fue publicado durante esta preparación. La correcta configuración de variables no sustituye las pruebas de integración de cada proveedor ni una revisión de seguridad del servicio desplegado.

Los workers de expiración y recordatorios forman parte del stack; los recordatorios están apagados por defecto. Habilita envíos externos únicamente después de configurar credenciales autorizadas, consentimiento y pruebas con destinatarios propios. El seed demo está prohibido con DEBUG=0.
