from django.contrib import admin
from .models import Campaign, Update

class UpdateInline(admin.TabularInline):
    model = Update
    extra = 0

@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'category', 'goal_amount', 'current_amount', 
                   'is_approved', 'created_at', 'end_date')
    list_filter = ('is_approved', 'category', 'created_at')
    search_fields = ('title', 'description', 'user__username', 'user__email')
    readonly_fields = ('current_amount',)
    inlines = [UpdateInline]
    actions = ['approve_campaigns']
    
    def approve_campaigns(self, request, queryset):
        updated = queryset.update(is_approved=True)
        self.message_user(request, f'{updated} campaigns were approved.')
    approve_campaigns.short_description = "Approve selected campaigns"

@admin.register(Update)
class UpdateAdmin(admin.ModelAdmin):
    list_display = ('title', 'campaign', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('title', 'content', 'campaign__title')
