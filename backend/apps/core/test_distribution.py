import os, secrets
from unittest.mock import patch
from django.test import TestCase, override_settings
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from apps.core.models import Tienda, Producto, Pedido, Promocion

class SyntheticCollection:
    def __init__(self): self.rows={}
    def update_one(self, query, update, upsert=False):
        key=(query['tienda_id'],query['slug'])
        row=self.rows.setdefault(key,{**update['$setOnInsert'],'_id':f'{len(self.rows)+1:024x}'})
        row.update(update.get('$set',{}))
    def find_one(self,query): return self.rows.get((query['tienda_id'],query['slug']))

class DistributionSafetyTests(TestCase):
    @override_settings(DEBUG=False)
    def test_demo_refuses_production_before_creating_users(self):
        with self.assertRaises(CommandError): call_command('seed_demo')
        self.assertFalse(get_user_model().objects.exists())

    def test_store_requires_staff_and_prevents_second_tenant(self):
        user=get_user_model().objects.create_user(username='owner')
        with self.assertRaises(CommandError): call_command('configure_store',owner='owner',name='Test')
        user.is_staff=True; user.save()
        call_command('configure_store',owner='owner',name='Test')
        with self.assertRaises(CommandError): call_command('configure_store',owner='owner',name='Other')
        self.assertEqual(Tienda.objects.count(),1)

    @override_settings(DEBUG=True)
    def test_synthetic_seed_is_repeatable_and_does_not_use_default_password(self):
        collection=SyntheticCollection(); repository=type('Repository',(),{'collection':collection})()
        password=secrets.token_urlsafe(24)
        with patch.dict(os.environ,{'DEMO_ADMIN_PASSWORD':password}), patch('apps.core.management.commands.seed_demo.ProductRepository',return_value=repository):
            call_command('seed_demo'); call_command('seed_demo')
        self.assertEqual(len(collection.rows),6)
        self.assertEqual(Producto.objects.count(),6)
        self.assertEqual(Pedido.objects.count(),6)
        self.assertEqual(Promocion.objects.count(),1)
        self.assertTrue(get_user_model().objects.get(username='demo-owner').check_password(password))
        self.assertFalse(get_user_model().objects.get(username='demo-customer').has_usable_password())

    def test_demo_refuses_existing_customer_installation(self):
        user=get_user_model().objects.create_user(username='client',is_staff=True)
        Tienda.objects.create(nombre='Existing client',id_usuario_propietario=user)
        with self.assertRaises(CommandError): call_command('seed_demo')
        self.assertEqual(get_user_model().objects.count(),1)
