
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST

from .forms import RegisterForm


# ==========================================
# ROLE-BASED REDIRECTION
# ==========================================

def redirect_user(user):

    if user.is_superuser or user.is_staff:
        return redirect('admin_dashboard:home')

    return redirect('dashboard')


# ==========================================
# USER REGISTRATION
# ==========================================

def register_view(request):

    # Redirect already logged-in users
    if request.user.is_authenticated:
        return redirect_user(request.user)

    if request.method == 'POST':

        form = RegisterForm(request.POST)

        if form.is_valid():

            # Create user account
            form.save()

            messages.success(
                request,
                "Your account has been created successfully! Please login."
            )

            # Redirect to login page
            return redirect('login')

        else:

            messages.error(
                request,
                "Please correct the errors in the registration form."
            )

    else:

        form = RegisterForm()

    return render(
        request,
        'accounts/register.html',
        {'form': form}
    )


# ==========================================
# COMMON USER / ADMIN LOGIN
# ==========================================

def login_view(request):

    # Redirect authenticated users based on role
    if request.user.is_authenticated:
        return redirect_user(request.user)

    if request.method == 'POST':

        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            user = form.get_user()

            # Login user
            login(request, user)

            messages.success(
                request,
                f"Welcome back, {user.username}!"
            )

            # Redirect based on user role
            return redirect_user(user)

        else:

            messages.error(
                request,
                "Invalid username or password. Please try again."
            )

    else:

        form = AuthenticationForm()

    return render(
        request,
        'accounts/login.html',
        {'form': form}
    )


# ==========================================
# COMMON USER / ADMIN LOGOUT
# ==========================================

@login_required
@require_POST
def logout_view(request):

    # Logout current user
    logout(request)

    messages.success(
        request,
        "You have been logged out successfully!"
    )

    # Redirect to common login page
    return redirect('login')
