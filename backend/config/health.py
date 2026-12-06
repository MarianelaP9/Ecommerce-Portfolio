from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.db import connection
from apps.core.infrastructure.mongo_client import get_mongo_client

@require_GET
def readiness(request):
    try:
        with connection.cursor() as cursor: cursor.execute('SELECT 1')
        get_mongo_client().admin.command('ping')
    except Exception:
        return JsonResponse({'status':'unavailable'},status=503)
    return JsonResponse({'status':'ok'})
