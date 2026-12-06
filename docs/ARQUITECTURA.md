# Arquitectura

La aplicación conserva React, TypeScript y Vite en el navegador; Django y Django REST Framework en el backend; PostgreSQL para usuarios, tienda, pedidos, pagos y configuración; MongoDB para el catálogo y sus variantes. No se convirtió en una aplicación multitenant compartida: `resolver_tienda` exige una única tienda en cada instalación y autoriza al propietario para las rutas privadas.

Los módulos authentication, catalog, core, landing, visual_config, instagram y shipping mantienen sus modelos, migraciones, servicios y adaptadores. Catalog, authentication y shipping separan responsabilidades de dominio, aplicación, infraestructura y presentación; otras áreas mantienen servicios de Django. Es una arquitectura modular con patrones hexagonales en varias áreas, sin afirmar que cada módulo sea un microservicio independiente.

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

Cada proyecto Compose obtiene su propia red y volúmenes postgres_data, mongo_data y media; producción agrega static y los datos de Caddy. No se declaran `container_name`, volúmenes externos ni rutas a los datos originales. `INSTALLATION_ID` separa las cookies incluso cuando dos instancias usan localhost con puertos distintos. No copiar identificadores o claves entre clientes.
