import os
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import connection, IntegrityError
from django.views.csrf import csrf_failure as default_csrf_failure
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST
from functools import lru_cache
from pymongo.errors import DuplicateKeyError
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.conf import settings

def landingpage(request):
    return render(request, "landingpage.html")

@never_cache
def csrf_failure(request, reason=""):
    # A previously opened form can outlive the CSRF secret rotated at login.
    # Reject the POST and offer a clean form. Never replay credentials.
    template = {
        "user_login": "loginpage.html",
        "user_registration": "registerpage.html",
    }.get(getattr(request.resolver_match, "url_name", None))
    if template:
        return render(request, template, {"expired_form": True}, status=403)
    return default_csrf_failure(request, reason=reason)


@never_cache
def loginn(request):
    return render(request, "loginpage.html")

@never_cache
def register(request):
    return render(request, "registerpage.html")

# Define the login function
@never_cache
def user_login(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        # Authenticate user
        user = authenticate(request, username=username, password=password)

        if user is not None:
            if not user.is_active:
                # User is inactive
                messages.error(request, "Your account is inactive. Please contact the admin.")
                return redirect('loginn')

            # Login the user
            login(request, user)

            if not (user.is_staff or user.is_superuser):
                try:
                    from ASTRAEUser.services.daily_login_service import grant_daily_login_bonus
                    bonus, granted = grant_daily_login_bonus(user)
                    if granted:
                        messages.success(request, f'Welcome back! +{bonus} daily login bonus earned.')
                except Exception:
                    pass

            if user.is_staff or user.is_superuser:
                # Redirect to admin home if user is staff
                return redirect('adminhome')
            else:
                # Redirect to user home if user is not staff
                return redirect('userhome')
        else:
            # Invalid username or password
            messages.error(request, "Invalid username or password.")
            return redirect('loginn')

    return render(request, 'loginpage.html')

@lru_cache(maxsize=1)
def registration_indexes():
    # Seed accounts have no email. Only non-empty addresses must be unique.
    connection.get_collection(User._meta.db_table).create_index(
        "email", unique=True, name="member_email",
        partialFilterExpression={"email": {"$gt": ""}},
    )


@require_POST
def user_registration(request):
    def reject(reason):
        messages.error(request, reason)
        return redirect("register")

    if os.getenv("REGISTRATION_CLOSED") == "1":
        return reject("Registration is temporarily unavailable.")
    username = User.normalize_username(request.POST.get("username", "").strip())
    email = request.POST.get("email", "").strip().lower()
    password = request.POST.get("password", "")
    if password != request.POST.get("confirm_password"):
        return reject("Passwords do not match.")
    if not username or not email or not password:
        return reject("Enter your username, email and password.")
    if len(password) > 128:
        return reject("Use 128 password characters or fewer.")
    user = User(username=username, email=email, is_active=True,
                first_name=request.POST.get("first_name", "").strip(),
                last_name=request.POST.get("last_name", "").strip())
    try:
        validate_email(email)
        for field in ("username", "email", "first_name", "last_name"):
            User._meta.get_field(field).clean(getattr(user, field), user)
        validate_password(password, user)
    except ValidationError as exc:
        return reject(exc.messages[0])
    registration_indexes()
    if User.objects.filter(username=username).exists():
        return reject("Username already exists. Choose another or sign in.")
    if User.objects.filter(email=email).exists():
        return reject("Email already registered. Please sign in.")
    user.set_password(password)
    try:
        user.save(force_insert=True)
    except (IntegrityError, DuplicateKeyError):
        return reject("Username or email already registered. Please sign in.")
    messages.success(request, "Account created. Sign in with your username and password.")
    return redirect("loginn")


# Define the logout function
def user_logout(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('landingpage')