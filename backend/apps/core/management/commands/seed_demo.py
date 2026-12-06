"""Reproducible synthetic data; refused in production and in unrelated installations."""
import os, getpass, io
from datetime import timedelta
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.core.files.base import ContentFile
from django.utils import timezone
from PIL import Image, ImageDraw
from apps.core.models import Tienda, Producto, Pedido, ItemPedido, Promocion, ConfiguracionPago, ConfiguracionEntrega
from apps.core.payments import TRANSFER_PUBLIC_FIELDS
from apps.catalog.infrastructure.repositories import ProductRepository
from apps.landing.models import ConfiguracionLanding

class Command(BaseCommand):
    help='Create only local synthetic demo data; no default account or production execution.'
    def handle(self,*args,**options):
        if not settings.DEBUG: raise CommandError('Demo seeding is forbidden in production.')
        if Tienda.objects.exclude(nombre='Estudio Nube · DEMO').exists():
            raise CommandError('Refusing to seed an existing unrelated store.')
        users=get_user_model()
        owner=users.objects.filter(username='demo-owner').first()
        if owner and not Tienda.objects.filter(nombre='Estudio Nube · DEMO',id_usuario_propietario=owner).exists():
            raise CommandError('Existing username is not owned by this demo.')
        if not owner:
            password=os.getenv('DEMO_ADMIN_PASSWORD') or getpass.getpass('New local demo administrator password: ')
            validate_password(password)
            owner=users.objects.create_superuser(username='demo-owner',email='owner@example.test',password=password,first_name='Demo',last_name='Local')
        if not Tienda.objects.exists():
            call_command('configure_store',owner=owner.username,name='Estudio Nube · DEMO',template='editorial')
        store=Tienda.objects.get(id_usuario_propietario=owner)
        if users.objects.filter(username='demo-customer').exists():
            buyer=users.objects.get(username='demo-customer')
        else:
            buyer=users.objects.create_user(username='demo-customer',email='buyer@example.test')
            buyer.set_unusable_password(); buyer.save()
        ConfiguracionPago.objects.filter(tienda=store).update(datos={'transfer':{'enabled':True,'fields':{
            **{key:'DEMO - NO TRANSFERIR' for key in TRANSFER_PUBLIC_FIELDS},'confirmation_email':'payments@example.test'}}})
        ConfiguracionEntrega.objects.filter(tienda=store).update(datos={'pickup':{'enabled':True,'address':'Ubicación ficticia de demostración','schedule':'Lun a Vie 09:00 a 18:00'}})
        landing=ConfiguracionLanding.objects.get(tienda=store)
        landing.descripcion='Tienda ficticia para explorar catálogo, variantes y gestión. No realizar pagos ni despachos.'
        landing.contenido={'contacto':{'correo':'store@example.test'},'beneficios':[{'titulo':'Datos ficticios','descripcion':'Compra de demostración','icono':'store'}]}
        landing.save()
        repo=ProductRepository()
        examples=[('Bolso Lienzo','Accesorios',15990,'#355e59'),('Cuaderno Aurora','Papelería',8990,'#8b5a6b'),('Lámina Horizonte','Decoración',12990,'#c28b52'),('Estuche Brisa','Accesorios',6990,'#47768a'),('Agenda Prisma','Papelería',11990,'#666896'),('Caja Estudio','Decoración',9990,'#b66d55')]
        featured=[]
        for index,(name,category,price,color) in enumerate(examples,1):
            slug=f'demo-product-{index}'
            product,_=Producto.objects.get_or_create(id_tienda=store,nombre=name,defaults={'precio':price,'stock':30})
            image=Image.new('RGB',(720,720),'#ede9e1'); draw=ImageDraw.Draw(image)
            draw.rounded_rectangle((180,160,540,540),radius=32,fill=color)
            draw.text((230,590),'DEMO '+str(index),fill='#333333')
            buffer=io.BytesIO(); image.save(buffer,format='PNG')
            from django.core.files.storage import default_storage
            image_path=f'landing/images/demo-product-{index}.png'
            if not default_storage.exists(image_path): default_storage.save(image_path,ContentFile(buffer.getvalue()))
            document={'tienda_id':str(store.pk),'id_producto':product.pk,'nombre':name,'slug':slug,'categoria':category,'descripcion':'Producto ficticio. Imagen geométrica generada para esta demostración.','activo':True,'precio':price,'stock':30,'imagenes':[settings.STORE_MAIL_PUBLIC_API_URL.rstrip('/')+settings.MEDIA_URL+image_path],
                'variantes':[{'sku':f'DEMO-{index}-N','precio':price,'stock':20,'atributos_variante':[{'clave':'color','etiqueta':'Color','valor':'Natural'}]},{'sku':f'DEMO-{index}-A','precio':price,'stock':10,'atributos_variante':[{'clave':'color','etiqueta':'Color','valor':'Azul'}]}],
                'atributos_generales':[{'clave':'material','etiqueta':'Material','valor':'Demo'}],'fecha_creacion':timezone.now()}
            images=document.pop('imagenes')
            query={'tienda_id':str(store.pk),'slug':slug}
            repo.collection.update_one(query,{'$setOnInsert':document,'$set':{'imagenes':images}},upsert=True)
            featured.append(str(repo.collection.find_one(query)['_id']))
            order,created=Pedido.objects.get_or_create(tienda=store,identificador=f'DEMO-{index:03}',defaults={'comprador':buyer,'nombre_contacto':f'Cliente Demo {index}','correo_contacto':'buyer@example.test','monto_total':price,'estado':['pagado','entregado','pendiente'][index%3],'metodo_pago':'Transferencia','medio_pago':'Transferencia','entrega':{'metodo':'Retiro'},'stock_descontado':False})
            if created:
                ItemPedido.objects.create(id_pedido=order,id_producto=product,nombre_producto=name,sku=f'DEMO-{index}-N',cantidad=1,precio_unitario=price)
                Pedido.objects.filter(pk=order.pk).update(fecha_creacion=timezone.now()-timedelta(days=index))
        landing.imagen_principal.name='landing/images/demo-product-1.png'
        landing.contenido.update({'productos_destacados':featured,'categorias':['Accesorios','Papelería','Decoración']})
        landing.save()
        Promocion.objects.get_or_create(tienda=store,codigo='DEMO10',defaults={'nombre':'Descuento demo 10%','tipo':'percentage','valor':10,'activa':True,'fecha_inicio':timezone.now()-timedelta(days=1)})
        self.stdout.write('Synthetic demo ready: 6 products, 12 variants, 6 orders, DEMO10 promotion. Local owner: demo-owner. Password is only in your local environment or supplied interactively. No payments, emails or shipments were sent.')
