from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from django.db import transaction
from apps.core.models import Tienda, ConfiguracionPago, ConfiguracionEntrega
from apps.landing.models import ConfiguracionLanding
from apps.visual_config.models import ConfiguracionVisual

class Command(BaseCommand):
    help = 'Create the single store for a new installation without importing private data.'
    def add_arguments(self, parser):
        parser.add_argument('--owner', required=True)
        parser.add_argument('--name', required=True)
        parser.add_argument('--template', choices=['editorial','minimal','visual','catalog'],default='editorial')
    @transaction.atomic
    def handle(self, *args, **options):
        try: owner=get_user_model().objects.get(username=options['owner'],is_active=True,is_staff=True)
        except get_user_model().DoesNotExist: raise CommandError('An active staff owner is required.') from None
        if Tienda.objects.exists():
            raise CommandError('This installation already has a store. Use its authenticated administration panel.')
        store=Tienda.objects.create(nombre=options['name'],id_usuario_propietario=owner)
        ConfiguracionLanding.objects.create(tienda=store,titulo=store.nombre,descripcion='',texto_boton='Ver catálogo',contenido={'contacto':{'correo':''}})
        ConfiguracionVisual.objects.create(tienda=store,plantilla_seleccionada=options['template'])
        ConfiguracionPago.objects.create(tienda=store,datos={})
        ConfiguracionEntrega.objects.create(tienda=store,datos={})
        self.stdout.write('Store created. Configure identity, legal content, payments and delivery in the administration panel.')
