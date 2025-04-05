"""
Utility functions for the Sahyog application
"""
from django.utils.formats import number_format
from django.utils import timezone
from datetime import datetime

def send_notification_email(recipient_email, subject, message):
    """
    Mock function to send email notifications.
    In a production environment, this would use an actual email service.
    """
    print(f"Sending email to: {recipient_email}")
    print(f"Subject: {subject}")
    print(f"Message: {message}")
    # In production, implement actual email sending functionality
    return True

def format_currency(amount):
    """Format a number as INR currency"""
    return f"₹{number_format(amount, decimal_pos=2, use_l10n=True)}"

def format_date(date):
    """Format a date nicely"""
    if not date:
        return ""
    if isinstance(date, datetime):
        return date.strftime("%d %b, %Y")
    return date

def get_campaign_category_icon(category):
    """Get appropriate icon for campaign category"""
    icons = {
        'emergency': 'fa-bolt',
        'community': 'fa-users',
        'children': 'fa-child',
        'elderly': 'fa-user-clock',
        'international': 'fa-globe',
        'education': 'fa-book',
        'other': 'fa-hand-holding-heart'
    }
    return icons.get(category, 'fa-hand-holding-heart')