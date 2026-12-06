# Respaldo y restauración

Respalda PostgreSQL, MongoDB, multimedia y las claves de cifrado de cada instalación; configura acceso mínimo, cifrado y almacenamiento fuera del servidor. Mantén las claves fuera de repositorios y ZIP para clientes. Define retención y objetivos de recuperación según el negocio.

El kit Linux conserva `deploy/backup.sh` y `deploy/restore.sh`, adaptados al proyecto Compose y al identificador de instalación. Ejecuta desde la raíz, con `deploy/.env` configurado:

```bash
bash deploy/backup.sh
# En una instalación aislada de ensayo, nunca sobre datos sin respaldo:
bash deploy/restore.sh IDENTIFICADOR_DEL_RESPALDO
```

La restauración pide escribir RESTAURAR y reemplaza datos de la instalación seleccionada. Detiene web, backend y ambos trabajadores antes de escribir. Comprueba siempre ruta, proyecto, nombre de base y fecha antes de confirmar. No ejecutar con archivos de otro cliente. Este procedimiento no fue probado contra un backup comercial real durante la preparación.

En Windows usa Docker Desktop y herramientas oficiales para crear volcados binarios: evita redirigir binarios mediante Windows PowerShell 5, que puede alterar bytes. Puedes ejecutar el kit en Linux/WSL autorizado o generar archivos dentro del contenedor y copiarlos con `docker compose cp`. Un backup solo cuenta como válido después de restaurarlo en una instalación desechable y comprobar registros, archivos y descifrado.

## Procedimiento portable verificado con datos ficticios

Desde la raíz de la instalación, en Windows o Linux con Python y Docker Compose:

```bash
python scripts/backup.py backup backups/mi-respaldo
python scripts/backup.py restore backups/mi-respaldo --confirm-installation NOMBRE_COMPOSE_DE_ESTA_INSTALACION
```

La carpeta de destino debe ser nueva. El manifiesto exige el mismo proyecto Compose y valida SHA-256 de PostgreSQL, MongoDB y multimedia antes de restaurar. La restauración reemplaza los datos y archivos únicamente de esa instalación y detiene sus escritores; requiere escribir su nombre exacto. Rechaza rutas inseguras y enlaces en el TAR. No utiliza PowerShell para transportar binarios.

El ensayo realizado reinició los servicios, alteró una tienda ficticia y stock, agregó un archivo de prueba y restauró el respaldo. Se compararon huellas de 52 tablas SQL, 2 colecciones MongoDB y 6 archivos por versión. El resultado se registra en PRUEBAS.md. Esto comprueba el procedimiento con datos de demostración, no la recuperación de un cliente productivo.

Conserva también las claves de cifrado y el entorno original en un almacén seguro separado. Los respaldos contienen información del negocio: `backups/` está excluido de Git y ZIP. No uses un respaldo de otro cliente. El kit de producción Linux requiere su propio ensayo en el servidor elegido.
