from django.urls import path
from . import views

app_name = 'donations'

urlpatterns = [
    path('campaign/<int:campaign_id>/', views.donate, name='donate'),
    path('verify/', views.verify_payment, name='verify_payment'),
    path('cancel/', views.cancel_payment, name='cancel_payment'),
]