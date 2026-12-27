from django.contrib.admin.apps import AdminConfig
from django.contrib.auth.apps import AuthConfig
from django.contrib.contenttypes.apps import ContentTypesConfig

class Admin(AdminConfig):
    default_auto_field = "django_mongodb_backend.fields.ObjectIdAutoField"

class Auth(AuthConfig):
    default_auto_field = "django_mongodb_backend.fields.ObjectIdAutoField"

class ContentTypes(ContentTypesConfig):
    default_auto_field = "django_mongodb_backend.fields.ObjectIdAutoField"
