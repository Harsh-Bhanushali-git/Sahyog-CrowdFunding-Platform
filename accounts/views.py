from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import LoginForm, RegistrationForm, ProfileForm
from .models import User

def login_view(request):
    if request.user.is_authenticated:
        return redirect('index')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            remember = form.cleaned_data['remember_me']
            
            # Try to find the user by email
            try:
                user_by_email = User.objects.get(email=email)
                user = authenticate(request, username=user_by_email.username, password=password)
                
                if user is not None:
                    login(request, user)
                    if not remember:
                        request.session.set_expiry(0)
                    next_page = request.GET.get('next', 'index')
                    return redirect(next_page)
                else:
                    form.add_error(None, 'Invalid email or password')
            except User.DoesNotExist:
                form.add_error(None, 'No account found with this email')
    else:
        form = LoginForm()
    
    return render(request, 'login.html', {
        'form': form,
        'title': 'Login'
    })

def logout_view(request):
    logout(request)
    return redirect('index')

def register_view(request):
    if request.user.is_authenticated:
        return redirect('index')
    
    if request.method == 'POST':
        print("Received POST request to register_view")
        form = RegistrationForm(request.POST)
        if form.is_valid():
            print("Form is valid, creating user")
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully! Welcome to Sahyog.')
            return redirect('index')
        else:
            print("Form validation errors:", form.errors)
            print("Form non-field errors:", form.non_field_errors())
    else:
        form = RegistrationForm()
    
    return render(request, 'register.html', {
        'form': form,
        'title': 'Register'
    })

@login_required
def profile_view(request):
    if request.method == 'POST':
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated.')
            return redirect('accounts:profile')
    else:
        form = ProfileForm(instance=request.user)
    
    # Get user donations and campaigns
    user_donations = request.user.donations.all().order_by('-created_at')
    user_campaigns = request.user.campaigns.all().order_by('-created_at')
    
    return render(request, 'profile.html', {
        'form': form,
        'user_donations': user_donations,
        'user_campaigns': user_campaigns,
        'title': 'My Profile'
    })

# Error handlers
def error_403(request, exception):
    return render(request, '403.html', status=403)

def error_404(request, exception):
    return render(request, '404.html', status=404)

def error_500(request):
    return render(request, '500.html', status=500)
