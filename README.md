# Ecommerce-Portfolio

[![Full stack checks](https://github.com/MarianelaP9/Ecommerce-Portfolio/actions/workflows/ci.yml/badge.svg)](https://github.com/MarianelaP9/Ecommerce-Portfolio/actions/workflows/ci.yml)

Versión orientada a presentar capacidades técnicas en un portafolio profesional. Plataforma modular para que un negocio gestione catálogo, ventas, contenido e identidad visual desde una misma aplicación.

> Distribución independiente con identidad configurable y créditos del equipo. Reutilización para portafolio y ventas comunicada por su responsable; no se otorga una licencia abierta. Consulta [derechos y branding](docs/DERECHOS_Y_BRANDING.md).

## Capacidades implementadas

Cuatro plantillas personalizables; landing y editor visual; catálogo con búsqueda/filtros; productos, atributos y variantes; carrito y checkout; inventario y stock; autenticación y permisos de propietario; pedidos, promociones, dashboard y reportes; multimedia; actividades, servicios/talleres y solicitudes; notificaciones, correo y marketing. Se conservan los adaptadores de pagos y logística del proyecto original. Su verificación se distingue en [PRUEBAS](docs/PRUEBAS.md).

## Stack y estructura

React 18, TypeScript 5, React Router 7 y Vite (actualizado por seguridad); Tailwind CSS 4; Django 5.2 y Django REST Framework; PostgreSQL 15 y MongoDB 8; Docker Compose; Gunicorn/Caddy en el kit de producción. Las versiones npm están fijadas por lockfiles y las dependencias Python directas en `backend/requirements.txt`.

```text
backend/apps/       authentication, catalog, core, landing, visual_config, instagram, shipping
backend/config/     configuración, URLs, salud y configuración de pruebas
frontend/src/       aplicación React, módulos funcionales y componentes compartidos
frontend/tests/     pruebas de componentes y harnesses visuales
scripts/            generación de entorno e instalación Windows/Linux
deploy/             kit independiente de producción, HTTPS y respaldo
postman/            colecciones y simulaciones locales
docs/               instalación, arquitectura, operación, seguridad y resultados
```

```mermaid
flowchart LR
  B[Navegador React + TypeScript] -->|API REST| D[Django + DRF]
  D --> P[(PostgreSQL: identidad, pedidos, configuración)]
  D --> M[(MongoDB: productos y variantes)]
  D --> F[Archivos multimedia por instalación]
  D --> A[Adaptadores de pagos, logística, correo y redes]
  W[Expirador y recordatorios] --> D
  C[Caddy: HTTPS y archivos estáticos en producción] --> D
  B --> C
```

## Ejecución local

Requiere Docker con motor activo, Compose v2 y Python 3.11+. Desde esta carpeta:

```powershell
python scripts/init_env.py
docker compose up -d --build --wait --wait-timeout 300
docker compose exec backend python manage.py seed_demo
```

Frontend: http://localhost:5174 · API: http://localhost:8001/api/ · Panel: http://localhost:5174/emprendedor · Django admin: http://localhost:8001/admin/ · Mailpit: http://localhost:8026.

Cada edición usa nombres, puertos, volúmenes, claves y cookies independientes. No necesitas bases originales. Las migraciones se aplican al inicio; el seed crea Estudio Nube DEMO, 6 productos, 12 variantes, 6 pedidos ficticios y el cupón DEMO10. No realices transferencias: la demostración no cobra ni genera despachos. Accede como `demo-owner`, con la contraseña aleatoria `DEMO_ADMIN_PASSWORD` de tu `.env` local. No existe una contraseña administrativa universal.

Para crear una tienda vacía y un administrador propio usa `scripts/Install-Store.ps1` sin `-Demo`; en Linux usa `bash scripts/install-store.sh`. Detalles de migraciones, variables y pruebas en [INSTALACION](docs/INSTALACION.md). Solo VITE_API_URL y el identificador público de Google llegan al navegador; las claves privadas se configuran en el backend.

## Calidad y estado

```bash
cd frontend
npm ci
npm run build
npm run test:unit
```

Consulta los resultados ejecutados, las omisiones justificadas y el alcance de la verificación en [PRUEBAS](docs/PRUEBAS.md). La construcción del frontend y una selección de pruebas no equivalen a certificar el sistema ni cada proveedor externo. El estado de los repositorios y CI se consulta en GitHub; no se desplegaron servicios productivos.

Validación local: **1.640 pruebas backend (4 omitidas), 105 suites frontend, Docker real, navegación y restauración verificados**. El workflow de CI comprueba el código con datos efímeros; su resultado más reciente está en la pestaña Actions.

## Participación y colaboración

Marianela Pareja: Product Owner, levantamiento, priorización y gestión de requerimientos; participación declarada en decisiones de arquitectura y desarrollo. El historial original respalda contribuciones e integración en actividades/talleres, carrito mixto, devoluciones/conciliación, plantillas y marketing, sin atribución exclusiva. [Créditos del equipo y alcance de la evidencia](CREDITS.md).

## Documentación

[Arquitectura](docs/ARQUITECTURA.md) · [Instalación](docs/INSTALACION.md) · [Configuración](docs/CONFIGURACION_TIENDA.md) · [Integraciones](docs/INTEGRACIONES.md) · [Administrador](docs/MANUAL_ADMINISTRADOR.md) · [Despliegue](docs/DESPLIEGUE.md) · [Seguridad](docs/SEGURIDAD.md) · [Respaldos](docs/RESPALDO_Y_RESTAURACION.md) · [Mantenimiento](docs/MANTENIMIENTO.md) · [Requisitos de producción](docs/REQUISITOS_PRODUCCION.md) · [Derechos y branding pendientes](docs/DERECHOS_Y_BRANDING.md).

## Capturas reales

Tienda ficticia verificada en navegador con PostgreSQL y MongoDB aislados, con identidad comercial configurable.

![Plantilla editorial en escritorio](docs/capturas/plantilla-1-1440.png)

![Plantilla visual en móvil](docs/capturas/plantilla-3-390.png)
