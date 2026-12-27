from django.db import connection
from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET
from django.contrib.auth.models import User
from ASTRAEUser.models import Order

@never_cache
@require_GET
def health(request):
    try:
        collections = set(connection.introspection.table_names())
        ready = {User._meta.db_table, Order._meta.db_table, "django_session"} <= collections
    except Exception:
        ready = False
    return JsonResponse({"database": "ready" if ready else "unavailable"}, status=200 if ready else 503)
