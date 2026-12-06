# Autenticación por cookies y CSRF

GET `/api/auth/csrf/` devuelve `{"exito":true,"data":{"csrfToken":"token enmascarado"}}`, instala la cookie CSRF de esta instalación y usa Cache-Control no-store. No devuelve credenciales de autenticación.

Las escrituras autenticadas exclusivamente con la cookie HttpOnly requieren `X-CSRFToken`, la cookie CSRF y un origen permitido. Sin ellos responden 403. GET/HEAD siguen disponibles sin token CSRF. La cabecera explícita Authorization Token conserva su contrato para clientes API. CORS y CSRF_TRUSTED_ORIGINS deben incluir únicamente el dominio de la tienda.

El frontend usa tokens explícitos; el cierre de sesión sin token usa `cookieRequest`, que obtiene el token enmascarado desde el mismo origen de la API antes de enviar la escritura. Los nuevos clientes basados exclusivamente en cookies deben reutilizar este adaptador.

Verificación repetible: `python manage.py test apps.authentication.tests.test_cookie_csrf --settings=config.test_all` (PostgreSQL de QA). Prueba rechazo sin CSRF, aceptación válida, rechazo de origen ajeno y compatibilidad de Authorization.

Referencia del mecanismo: [autenticación de sesión en Django REST Framework](https://www.django-rest-framework.org/api-guide/authentication/#sessionauthentication).
