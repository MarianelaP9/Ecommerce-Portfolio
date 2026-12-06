"""CSRF bootstrap for clients using HttpOnly cookie authentication."""
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET

@never_cache
@ensure_csrf_cookie
@require_GET
def csrf_token(request):
    return JsonResponse({'exito': True, 'data': {'csrfToken': get_token(request)}})
