from django.db import connection, DatabaseError
from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET


@never_cache
@require_GET
def health(request):
    ready = False
    if connection.vendor != "unknown":
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1 FROM auth_user WHERE 1=0")
                cursor.execute('SELECT 1 FROM "ASTRAEUser_order" WHERE 1=0')
            ready = True
        except DatabaseError:
            pass
    return JsonResponse({"database": "ready" if ready else "unavailable"}, status=200 if ready else 503)
