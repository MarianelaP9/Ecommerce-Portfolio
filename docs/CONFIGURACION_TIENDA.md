# Configuración de tienda

La plataforma admite una tienda por instalación. El propietario se autentica en `/emprendedor`; Django admin está en `/admin/`. Crea al propietario con `createsuperuser` y asócialo mediante `configure_store`.

Desde el panel existente se administran nombre y descripción; logotipo del negocio; favicon derivado del logo de tienda; colores y fuentes; plantillas editorial, minimal, visual y catalog; portada, banners, carrusel, beneficios y bloques; contacto, ubicación y redes; categorías y productos; variantes e inventario; métodos de pago y despacho; páginas legales; correo y marketing. El dominio y los transportes técnicos se configuran en variables de entorno y en la infraestructura de despliegue.

La identidad comercial es configurable por tienda: nombre, logotipo, colores y fuentes. No se incluye un logo fijo de otra organización. Consulta `DERECHOS_Y_BRANDING.md`.

Antes de entregar una tienda a un cliente solicita: dominio y responsable técnico; autorización sobre logo, fotografías, videos y tipografías; datos comerciales y contacto; catálogo, SKU, precios, stock y variantes; credenciales propias de pago y logística; remitente de correo verificado; políticas comerciales y legales revisadas; responsables de soporte, backups y administración. No importar contactos ni pedidos de otra instalación.
