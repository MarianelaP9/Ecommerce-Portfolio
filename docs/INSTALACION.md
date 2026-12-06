# Instalación

Requisitos: Docker Desktop con motor Linux iniciado y Docker Compose v2 con soporte de `--wait`; Python 3.11 o posterior para generar configuración. Para compilar sin contenedores: Node.js 22.12 o posterior. Python 3.13 fue utilizado en las comprobaciones nativas de esta preparación.

Desde la raíz de esta copia, PowerShell:

```powershell
python scripts/init_env.py
docker compose config --quiet
docker compose up -d --build --wait --wait-timeout 300
docker compose exec backend python manage.py migrate --noinput
docker compose exec backend python manage.py sync_mongo_indexes
docker compose exec backend python manage.py seed_demo
```

El generador se niega a sobrescribir un `.env` existente. Genera claves y contraseñas nuevas, incluyendo `DEMO_ADMIN_PASSWORD` para la cuenta local `demo-owner`. Consulta su valor únicamente en tu archivo local; nunca lo publiques. `demo-customer` no tiene contraseña utilizable. El seed rechaza producción, una tienda ajena y la reutilización de un usuario preexistente que no pertenezca a la demo. Repetir el seed no duplica su catálogo, pedidos o promoción.

Instalación asistida de demostración en Windows:

```powershell
.\scripts\Install-Store.ps1 -Demo
```

Para una tienda nueva sin datos de ejemplo, ejecuta el script sin `-Demo`: solicita crear un superusuario de Django y asociarlo como propietario de la única tienda. Alternativa explícita:

```powershell
docker compose exec backend python manage.py createsuperuser
docker compose exec backend python manage.py configure_store --owner MI_USUARIO --name "Mi negocio" --template editorial
```

En Linux:

```bash
bash scripts/install-store.sh --demo
# Sin --demo: administrador y tienda vacía, con preguntas interactivas.
```

No se requiere restaurar ninguna base existente. El backend aplica migraciones y valida los índices Mongo al arrancar; los trabajadores esperan a que el backend esté saludable. Las bases no publican puertos al host. La configuración local usa una red interna sin salida a proveedores externos; captura SMTP en Mailpit. Conserva las integraciones para configurarlas después en un entorno autorizado.

Para otra instalación de la misma edición, copia únicamente el paquete limpio y ejecuta `python scripts/init_env.py --name tienda_dos`; asigna también puertos distintos en `.env`. Nunca copies `.env`, volúmenes o `backend/media` desde otro cliente.

Pruebas:

```powershell
cd frontend
npm ci
npm run build
npm run test:reports
npm run test:dashboard
npm run test:visual
npm run test:editor-ux
cd ..
docker compose exec backend python manage.py test apps --noinput
```

`config.distribution_test` es exclusivamente una configuración de pruebas unitarias con SQLite y esquema creado desde modelos. No ejecuta las migraciones PostgreSQL ni demuestra el comportamiento de MongoDB; para eso se requiere la suite con las bases reales. No usarla como servidor de demostración ni en producción. Consulta `PRUEBAS.md` para los resultados y fallos conocidos, sin confundirlos con una aprobación de producción.
