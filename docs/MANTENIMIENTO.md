# Mantenimiento

Revisa versiones y avisos antes de actualizar; usa `npm ci`, lockfiles, versiones Python fijadas y builds nuevos. Verifica `npm audit`, `pip-audit`, Gitleaks, suites de API, frontend, permisos y migraciones. El servidor base y las imágenes también necesitan escaneo y actualizaciones; sus etiquetas no equivalen a una comprobación de seguridad del host.

Antes de migraciones o cambios de configuración: respaldo verificable, plan de reversión y entorno de ensayo independiente. Nunca mezcles volúmenes, usuarios ni claves de instalaciones. Revisa `/api/health/`, logs con acceso restringido, espacio libre, expirador de pedidos y entrega de correo. No registres tokens, cuerpos de pago ni información privada innecesaria.

Las suites frontend de checkout, carrito invitado y retiro conservan fallos de harness detectados en esta preparación: faltan mocks para cartTransfer o useComunasChilexpress. No se modificó la lógica comercial para hacerlos pasar. Ver `PRUEBAS.md` para resultados actuales. Antes de producción completa su cobertura y corrige los adaptadores de prueba frente a los contratos vigentes.
