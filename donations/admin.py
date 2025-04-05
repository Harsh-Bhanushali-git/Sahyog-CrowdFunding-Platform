from django.contrib import admin
from .models import Donation

@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'campaign', 'amount', 'payment_status', 'created_at', 'payment_method')
    list_filter = ('payment_status', 'payment_method', 'created_at', 'anonymous')
    search_fields = ('user__username', 'user__email', 'campaign__title', 'payment_id', 'order_id')
    readonly_fields = ('payment_id', 'order_id', 'payment_status', 'payment_method')
