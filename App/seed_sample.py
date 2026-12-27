"""Initialize a dedicated QA database only. Never seed a customer installation."""
import os, json, secrets, sys
os.environ.setdefault("DJANGO_SETTINGS_MODULE","ASTRAE.settings")
import django
django.setup()
from django.contrib.auth.models import User
from ASTRAEUser.models import Category, Wallet
if os.getenv("SAMPLE_ONLY") != "1" or User.objects.exists():
    sys.exit("Use only an empty, isolated sample installation")
with open(os.open(sys.argv[1], os.O_WRONLY|os.O_CREAT|os.O_EXCL, 0o600), "w") as out:
    accounts = []
    for role in ["customer", "staff"]:
        username = role + "_" + secrets.token_hex(4)
        password = secrets.token_urlsafe(16)
        User.objects.create_user(username=username, password=password, is_staff=role=="staff")
        accounts.append(dict(role=role,login=username,password=password))
    Category.objects.get_or_create(slug="travel",defaults={"name":"Travel"})
    json.dump(accounts,out)
