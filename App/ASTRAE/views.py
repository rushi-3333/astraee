import os
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.conf import settings

def landingpage(request):
    return render(request, "landingpage.html")

def loginn(request):
    return render(request, "loginpage.html")

def register(request):
    return render(request, "registerpage.html")

# Define the login function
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

# Define the user registration function
def user_registration(request):
    if request.method == "POST":
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')

        if os.getenv("SAMPLE_ONLY") == "1":
            messages.error(request, "Registration is closed on this installation.")
            return redirect("loginn")
        if not username or not password or not email:
            messages.error(request, "Enter your name, email and password.")
            return redirect("register")
        try:
            validate_password(password)
        except ValidationError as exc:
            messages.error(request, exc.messages[0])
            return redirect("register")
        # Check if passwords match
        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect('register')

        # Check if username already exists
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('register')

        # Check if email already exists
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return redirect('register')

        # Create the user with is_active set to False
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name or "",
            last_name=last_name or "", is_active=False
        )
        user.is_active = False
        user.save()
        messages.success(request, "Registration received. An administrator must approve your account.")
        return redirect('loginn')

    return render(request, 'registerpage.html')

# Define the logout function
def user_logout(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('landingpage')