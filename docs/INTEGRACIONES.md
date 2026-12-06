# Integraciones

Se conserva la implementación de Transbank Webpay, PayPal, Mercado Pago, TUU, Linkify y transferencia; Chilexpress, Starken, tarifas y retiro; Google OAuth/Gmail; correo SMTP; Instagram, Google Analytics y Meta Pixel. Su presencia en código no certifica que cada cuenta o modalidad funcione con un proveedor real.

Las claves de pago de la tienda se configuran en el panel privado y se cifran con `PAYMENT_CREDENTIALS_KEY`. Otras credenciales de infraestructura se completan en `.env` local o en `deploy/.env`/gestor de secretos. La clave de cifrado debe conservarse de manera protegida junto con el plan de recuperación: perderla impide descifrar datos; cambiarla sin recifrar puede interrumpir integraciones.

Los archivos de ejemplo enumeran las variables leídas por el código. `VITE_API_URL` y `VITE_GOOGLE_CLIENT_ID` son públicos; nunca coloques secretos SMTP, claves privadas, contraseñas o tokens en variables VITE_. El identificador público de Google debe ser propio de la nueva instalación; Google es opcional. Para el backend configura también GOOGLE_CLIENT_ID cuando corresponda al flujo de autenticación implementado y GOOGLE_OAUTH_* para Gmail.

La demo solo habilita retiro y transferencia ficticia, marcada `DEMO - NO TRANSFERIR`; no hay cuentas bancarias utilizables ni pasarelas con credenciales por defecto. No efectúes transferencias. La confirmación manual de un pedido de prueba representa una simulación administrativa, no un pago validado por un proveedor.

Las pruebas de adaptadores usan mocks y fixtures cuando así se indica. Para sandbox oficial proporciona tus propias credenciales de prueba, comprueba retornos/webhooks en servidor, idempotencia, montos, firma y estados y conserva evidencias. No reutilizar la clave TUU que se encontraba incrustada en el frontend original; se retiró de esta entrega. La publicación Instagram, Gmail externo y recordatorios permanecen desactivados por defecto. La red interna del Compose local impide llegar a servicios productivos incluso si se introducen credenciales por error.

No se observaron credenciales activas ni se confirmó su titularidad contactando proveedores. Revisa y rota las candidatas del informe privado original con cada responsable, sin copiar valores a tickets o repositorios.
