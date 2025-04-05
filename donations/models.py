from django.db import models
from django.utils import timezone
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

class Donation(models.Model):
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed')
    ]
    
    amount = models.FloatField()
    comment = models.TextField(blank=True, null=True)
    anonymous = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='donations')
    campaign = models.ForeignKey('campaigns.Campaign', on_delete=models.CASCADE, related_name='donations')
    
    # Payment information
    payment_id = models.CharField(max_length=100, blank=True, null=True)
    order_id = models.CharField(max_length=100, blank=True, null=True)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    payment_method = models.CharField(max_length=50, blank=True, null=True)
    
    def __str__(self):
        return f'₹{self.amount} to {self.campaign.title}'

@receiver(post_save, sender=Donation)
def update_campaign_amount(sender, instance, created, **kwargs):
    """Update campaign's current amount after donation completion"""
    if instance.payment_status == 'completed':
        campaign = instance.campaign
        # Recalculate the current amount based on all completed donations
        completed_donations = Donation.objects.filter(
            campaign=campaign, payment_status='completed'
        )
        total_amount = sum(donation.amount for donation in completed_donations)
        campaign.current_amount = total_amount
        campaign.save()
