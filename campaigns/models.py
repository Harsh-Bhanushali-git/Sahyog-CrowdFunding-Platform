from django.db import models
from django.utils import timezone
from datetime import datetime
from django.conf import settings

class Campaign(models.Model):
    CATEGORY_CHOICES = [
        ('emergency', 'Emergency Food Relief'),
        ('community', 'Community Food Programs'),
        ('children', 'Children\'s Nutrition'),
        ('elderly', 'Elderly Support'),
        ('international', 'International Aid'),
        ('education', 'Food Education'),
        ('other', 'Other')
    ]
    
    title = models.CharField(max_length=120)
    short_description = models.CharField(max_length=250)
    description = models.TextField()
    goal_amount = models.FloatField()
    current_amount = models.FloatField(default=0.0)
    location = models.CharField(max_length=120)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField()
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='campaigns')
    
    def __str__(self):
        return self.title
    
    def progress(self):
        """Calculate percentage of goal reached"""
        if self.goal_amount == 0:
            return 0
        return min(int((self.current_amount / self.goal_amount) * 100), 100)
    
    def days_remaining(self):
        """Calculate days remaining until campaign ends"""
        if not self.end_date:
            return 0
        
        remaining = (self.end_date - timezone.now()).days
        return max(0, remaining)
    
    def is_ended(self):
        """Check if campaign has ended"""
        if not self.end_date:
            return False
        return self.end_date < timezone.now()
    
    def donor_count(self):
        """Get number of unique donors"""
        return self.donations.count()


class Update(models.Model):
    title = models.CharField(max_length=120)
    content = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name='updates')
    
    def __str__(self):
        return f'{self.title} for {self.campaign.title}'
