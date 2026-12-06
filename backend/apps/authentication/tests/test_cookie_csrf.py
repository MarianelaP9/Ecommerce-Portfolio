from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

class CookieCSRFTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='csrf-only', password='test-only-password')
        self.token = Token.objects.create(user=self.user)
        self.client = APIClient(enforce_csrf_checks=True)
        self.client.cookies[settings.AUTH_COOKIE_NAME] = self.token.key

    def test_cookie_write_without_csrf_is_rejected(self):
        self.assertEqual(self.client.post('/api/auth/logout/').status_code, 403)
        self.assertTrue(Token.objects.filter(pk=self.token.pk).exists())

    def test_cookie_write_with_masked_token_is_accepted(self):
        response = self.client.get('/api/auth/csrf/')
        self.assertIn('no-store', response['Cache-Control'])
        csrf = response.json()['data']['csrfToken']
        self.assertEqual(self.client.post('/api/auth/logout/', HTTP_X_CSRFTOKEN=csrf).status_code, 200)
        self.assertFalse(Token.objects.filter(pk=self.token.pk).exists())

    def test_cross_origin_write_is_rejected_even_with_token(self):
        csrf = self.client.get('/api/auth/csrf/').json()['data']['csrfToken']
        self.assertEqual(self.client.post('/api/auth/logout/', HTTP_X_CSRFTOKEN=csrf,
            HTTP_ORIGIN='https://untrusted.invalid').status_code, 403)

    def test_explicit_token_header_remains_usable_for_api_clients(self):
        self.client.cookies.clear()
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)
        self.assertEqual(self.client.post('/api/auth/logout/').status_code, 200)
