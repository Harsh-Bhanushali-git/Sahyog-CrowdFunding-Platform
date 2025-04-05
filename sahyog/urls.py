"""
URL configuration for sahyog project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Import views directly for top-level routes
from campaigns.views import home_view
from accounts.views import (
    error_403, error_404, error_500, login_view, logout_view, register_view, profile_view
)
from django.shortcuts import redirect

# Redirect view functions for backward compatibility
def login_redirect(request):
    return redirect('accounts:login')

def logout_redirect(request):
    return redirect('accounts:logout')

def register_redirect(request):
    return redirect('accounts:register')

def profile_redirect(request):
    return redirect('accounts:profile')

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Home page
    path('', home_view, name='index'),
    
    # App URLs
    path('accounts/', include('accounts.urls', namespace='accounts')), 
    path('campaigns/', include('campaigns.urls', namespace='campaigns')),
    path('donations/', include('donations.urls', namespace='donations')),
    
    # Account URL redirects for backward compatibility
    path('login/', login_redirect, name='login_redirect'),
    path('logout/', logout_redirect, name='logout_redirect'),
    path('register/', register_redirect, name='register_redirect'),
    path('profile/', profile_redirect, name='profile_redirect'),
]

# Error handlers
handler403 = error_403
handler404 = error_404
handler500 = error_500

# Serve static files in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
