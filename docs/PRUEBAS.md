# Verificación local — Portfolio

Cierre: 5 de diciembre de 2026. Se verificaron las copias full stack con React, TypeScript, Django, PostgreSQL 15 y MongoDB 8. Estos resultados no certifican producción ni proveedores externos.

| Comprobación | Resultado por esta versión |
| --- | --- |
| Backend completo en Docker, Linux/Python 3.11 | 1640 ejecutadas: 1636 aprobadas, 0 fallos, 0 errores, 4 omitidas |
| Frontend unitario/componentes/contratos | 105 de 105 programas aprobados |
| Checkout y despacho | 61 pruebas aprobadas |
| Retiro en tienda | 12 pruebas aprobadas |
| Transferencia de carrito | 6 pruebas aprobadas |
| TypeScript y Vite | Aprobados; permanece aviso de chunk mayor de 500 kB |
| Harnesses visuales autocontenidos con Edge | 11 programas aprobados, con 8 grupos de grabaciones omitidos explícitamente |
| Navegador con backend y bases reales | 8 vistas de las 4 plantillas a 390/1440 px; 0 desbordamientos, imágenes rotas o errores JS |
| Administración real | Dashboard, productos y pedidos con datos cargados; 0 errores JS/API |
| Postman HTTP local | 4 peticiones y 4 aserciones; 0 fallos |
| Aislamiento cruzado de las copias | 11 comprobaciones aprobadas |
| Persistencia y restauración ficticias | 52 tablas SQL, 2 colecciones y 6 archivos verificados por huellas |
| Instalación nueva sin demo | Migraciones, índices, propietario, configure_store, landing, plantilla y catálogo vacío verificados |
| Configuración local/producción | Compose válido, Django check --deploy sin avisos y rechazo sin SECRET_KEY |
| GitHub Actions | Workflow validado con actionlint 1.7.12; no ejecutado en GitHub |

## Alcance y omisiones

Las cuatro omisiones backend ya existían: venta y reproducción de talleres grabados deshabilitadas. El inventario original no contiene MyWorkshops.tsx. El harness de comercio conserva las aserciones del reproductor, las omite explícitamente en sus 8 combinaciones y sí ejecuta categorías, cotización/reintento y factura/RUT. No se habilitó una funcionalidad ausente ni se eliminaron esas pruebas.

Los scripts complementarios no ejecutados y sus requisitos están listados en [PRUEBAS_COMPLEMENTARIAS](PRUEBAS_COMPLEMENTARIAS.md). No se presentan como aprobados. Necesitan servidores/datasets antiguos de QA, HTTPS local u otros parámetros; no se ejecutan contra puertos o bases ajenos. Los orquestadores que los agrupan tampoco se contabilizan como pruebas adicionales aprobadas.

Webpay usa HTTP real contra un simulador sintético local, identificado y optativo. Mailpit recibe los correos locales. Google/Instagram, logística y las demás pasarelas usan fixtures/mocks en sus comprobaciones. No se hicieron cobros, despachos ni conexiones con credenciales comerciales. Los sandbox reales de proveedores quedan pendientes de credenciales propias y autorización.

## Correcciones comprobadas

Se corrigieron el transporte de correo opcional vacío, el arranque del simulador Webpay, el origen de retorno permitido en QA, fixtures de logística con TCC y pruebas de tarifas guardadas. La validación de pagos, montos, origen, permisos, stock y aislamiento sigue activa. Un ID fijo de tienda en una prueba se sustituyó por un ID diferente al creado, para evitar coincidencias de secuencias.

Los adaptadores frontend reflejan los imports y contratos vigentes: cartTransfer, comunas/sectores, referencias estables de hooks, items de cotización, API local y providers de feedback. Las pruebas de marketing y rutas reflejan la navegación actual; se mantienen las comprobaciones de estado, cantidades, errores y guardado.

El panel normaliza estados históricos únicamente para su selector manual y espera a que llegue el detalle antes de darle foco. La autenticación por cookies exige CSRF en escrituras; la cabecera Token conserva su contrato. Hay pruebas backend, frontend y HTTP real de estos controles.

## Reproducir

```bash
cd frontend
npm ci
npm run test:unit
npm run build
cd ..
docker compose up -d --build --wait
docker compose exec backend python manage.py seed_demo
python scripts/verify_demo.py
```

verify_demo crea un pedido ficticio, simula aprobación manual y comprueba idempotencia, CSRF y stock; úsalo solo en la instalación demo. Para repetir el backend completo:

```bash
docker compose -f docker-compose.yml -f compose.qa.yml up -d webpay_qa
docker compose exec -T -e OPENMIND_WEBPAY_SIMULATION=1 -e OPENMIND_WEBPAY_SIMULATION_URL=http://127.0.0.1:55442/transbank -e RUN_MAILPIT_INTEGRATION=1 -e MAILPIT_TEST_SMTP_HOST=mailpit -e MAILPIT_TEST_API_URL=http://mailpit:8025 backend python manage.py test apps --settings=config.test_all --noinput
```

Para navegador: npm ci en frontend y npx playwright install chromium; luego npm run test:distribution. En Windows puede reutilizarse Edge con $env:BROWSER_CHANNEL='msedge'. El programa lee únicamente las credenciales demo del .env local ignorado. Las capturas están en capturas/ y las estadísticas sin secretos en [QA_VERIFICACION.json](QA_VERIFICACION.json).

## Seguridad y distribución

Las auditorías finales de npm y los 33 paquetes Python instalados no detectaron avisos conocidos; Gunicorn 26.2.0 se comprobó por separado. setuptools heredado se actualizó a 84.2.1 en desarrollo y en la receta de producción. El cierre de entrega incluye Gitleaks sobre el contenido versionable y los ZIP; el detalle privado no se distribuye. No se escanearon CVE del sistema operativo de las imágenes ni se realizó una prueba de penetración completa.

Se conservaron las configuraciones locales generadas, fuera de Git y ZIP. El 6 de diciembre se adaptó la identidad comercial según el permiso verbal comunicado por la responsable y se repitieron las comprobaciones afectadas. Los resultados de CI remotos se consultan en Actions; el informe privado registra commit, visibilidad y enlaces.

## Actualización de identidad — 6 de diciembre de 2026

Tras retirar el logo y los contactos institucionales se repitieron las comprobaciones afectadas: 42 pruebas backend, 7 programas frontend, TypeScript/Vite, 5 peticiones Postman con 6 aserciones y 8 vistas públicas más 3 administrativas por edición. Todas aprobaron. Las nuevas capturas y estadísticas están incluidas. Los totales de la suite completa de la tabla corresponden a la línea base local del día 5; no se repitió innecesariamente toda la suite local. GitHub Actions ejecuta la suite completa sobre el código publicado y muestra el resultado por commit.

Las pruebas que antes exigían un logo fijo se adaptaron al contrato de identidad independiente: ausencia del logo, configuración del negocio, visibilidad de la versión y metadatos sin contactos institucionales. Se conservaron las demás aserciones y los créditos.
