from django.urls import path
from . import views

app_name = 'campaigns'

urlpatterns = [
    path('', views.campaign_list, name='list'),
    path('create/', views.create_campaign, name='create'),
    path('<int:campaign_id>/', views.campaign_detail, name='detail'),
    path('<int:campaign_id>/update/', views.add_update, name='add_update'),
    
    # Admin routes
    path('admin/', views.admin_campaign_list, name='admin_list'),
    path('admin/<int:campaign_id>/approve/', views.approve_campaign, name='approve'),
    path('admin/<int:campaign_id>/reject/', views.reject_campaign, name='reject'),
]