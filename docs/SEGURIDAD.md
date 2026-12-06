# Seguridad

Los ejemplos no contienen credenciales reutilizables. `.env`, datos, multimedia privada, logs, respaldos, claves, cachés, dependencias y compilados están excluidos de Git y ZIP. Los Docker build contexts excluyen también estos archivos y el historial Git. Cada instalación necesita secretos nuevos, nombres de bases y cookies diferentes.

En producción: DEBUG=0, hosts explícitos, CORS/CSRF con orígenes HTTPS, cookies Secure/HttpOnly, redirección HTTPS, HSTS y clave Fernet válida. Se conserva Argon2 para contraseñas, permisos del propietario, controles de tipos, validación multimedia, validación de stock y restricciones de BD. No se deshabilitó ningún control de producción para probar el sistema. La configuración SQLite es solo para pruebas unitarias y no ejecuta las migraciones originales.

Las integraciones verifican estados y montos en el backend y cuentan con pruebas de regresión, pero cada nuevo proveedor necesita pruebas de sandbox y de webhook. No confíes en un retorno del navegador como prueba de pago. Mantén desactivados los modos simulados y los flags QA en producción.

Pendiente de revisión específica antes de vender/desplegar: prueba HTTPS y configuración de dominios/cookies en el servidor elegido; permisos de cada endpoint; concurrencia y recuperación entre PostgreSQL y MongoDB; límites y retención de logs; escaneo de archivos; pruebas de webhooks con credenciales propias; recuperación completa desde un backup. Esta preparación no es una certificación ni una auditoría de penetración exhaustiva.

Gitleaks y auditorías npm/Python se ejecutaron sobre esta preparación; ver `PRUEBAS.md`. Cero avisos conocidos no demuestra ausencia de vulnerabilidades. No publicar valores detectados en historial, entornos o compilados; revocar/rotar con los responsables y revisar los accesos históricos. Conserva los avisos y licencias de terceros al distribuir recursos autorizados.

La autenticación personalizada por cookie valida ahora CSRF en escrituras. La cabecera Authorization explícita conserva su contrato. Hay pruebas de rechazo sin token, rechazo de origen ajeno y aceptación del token enmascarado; consulta [CONTRATO_CSRF](CONTRATO_CSRF.md). El cierre de sesión exclusivamente por cookie usa el adaptador seguro.

En desarrollo las aplicaciones, trabajadores y bases usan una red Docker interna. Un proxy sin credenciales conecta únicamente los puertos locales de frontend, API y Mailpit con sus servicios fijos. PostgreSQL y MongoDB no publican puertos. El proxy es de desarrollo; producción conserva su kit HTTPS independiente.

La imagen Python fija también `setuptools==84.2.1` mediante `backend/requirements-tools.txt`; se retiró la versión heredada 79.0.1 que tenía avisos de empaquetado. La auditoría incluye los 33 paquetes instalados y la dependencia adicional Gunicorn 26.2.0 del kit de producción. El análisis cubre avisos de paquetes Python/npm, no sustituye un escáner de CVE del sistema operativo ni una auditoría de penetración.
