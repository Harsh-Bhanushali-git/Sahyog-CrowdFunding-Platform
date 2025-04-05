from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import HttpResponseForbidden
from .models import Campaign, Update
from .forms import CampaignForm, UpdateForm
from sahyog.utils import get_campaign_category_icon

def home_view(request):
    """Homepage view"""
    # Get recent approved campaigns
    recent_campaigns = Campaign.objects.filter(
        is_approved=True
    ).order_by('-created_at')[:3]
    
    # Get campaigns ending soon
    ending_soon = Campaign.objects.filter(
        is_approved=True,
        end_date__gt=timezone.now()
    ).order_by('end_date')[:3]
    
    # Get campaigns with highest funding percentage
    most_funded = Campaign.objects.filter(
        is_approved=True
    ).order_by('-current_amount')[:3]
    
    # Calculate impact statistics
    total_campaigns = Campaign.objects.filter(is_approved=True).count()
    total_raised = sum(c.current_amount for c in Campaign.objects.filter(is_approved=True))
    
    # Get categories for the filter dropdown
    categories = dict(Campaign.CATEGORY_CHOICES)
    
    return render(request, 'index.html', {
        'recent_campaigns': recent_campaigns,
        'ending_soon': ending_soon,
        'most_funded': most_funded,
        'total_campaigns': total_campaigns,
        'total_raised': total_raised,
        'categories': categories,
        'get_icon': get_campaign_category_icon,
        'title': 'Home'
    })

def campaign_list(request):
    """List of campaigns view"""
    # Get filtering parameters
    category = request.GET.get('category')
    sort = request.GET.get('sort', 'recent')
    
    # Base query: only approved campaigns
    campaigns = Campaign.objects.filter(is_approved=True)
    
    # Apply category filter if specified
    if category:
        campaigns = campaigns.filter(category=category)
    
    # Apply sorting
    if sort == 'recent':
        campaigns = campaigns.order_by('-created_at')
    elif sort == 'goal':
        campaigns = campaigns.order_by('-goal_amount')
    elif sort == 'ending_soon':
        campaigns = campaigns.filter(end_date__gt=timezone.now()).order_by('end_date')
    
    # Get categories for the filter dropdown
    categories = dict(Campaign.CATEGORY_CHOICES)
    
    return render(request, 'campaigns.html', {
        'campaigns': campaigns,
        'categories': categories,
        'current_category': category,
        'current_sort': sort,
        'get_icon': get_campaign_category_icon,
        'title': 'Browse Campaigns'
    })

def campaign_detail(request, campaign_id):
    """Campaign detail view"""
    campaign = get_object_or_404(Campaign, id=campaign_id)
    
    # Show non-approved campaigns only to admins and the creator
    if not campaign.is_approved and not request.user.is_authenticated:
        return HttpResponseForbidden("You don't have permission to view this campaign")
    
    if not campaign.is_approved and not (request.user == campaign.user or request.user.is_admin):
        return HttpResponseForbidden("You don't have permission to view this campaign")
    
    # Get campaign updates
    updates = campaign.updates.order_by('-created_at')
    
    # Get recent donations
    recent_donations = campaign.donations.filter(payment_status='completed').order_by('-created_at')[:5]
    
    return render(request, 'campaign_detail.html', {
        'campaign': campaign,
        'updates': updates,
        'recent_donations': recent_donations,
        'get_icon': get_campaign_category_icon,
        'title': campaign.title
    })

@login_required
def create_campaign(request):
    """Create new campaign view"""
    if request.method == 'POST':
        form = CampaignForm(request.POST)
        if form.is_valid():
            campaign = form.save(commit=False)
            campaign.user = request.user
            campaign.save()
            
            messages.success(request, 'Your campaign has been created and is pending approval.')
            return redirect('campaigns:detail', campaign_id=campaign.id)
    else:
        form = CampaignForm()
    
    return render(request, 'create_campaign.html', {
        'form': form,
        'title': 'Create Campaign'
    })

@login_required
def add_update(request, campaign_id):
    """Add update to campaign view"""
    campaign = get_object_or_404(Campaign, id=campaign_id)
    
    # Only campaign owner can add updates
    if request.user != campaign.user and not request.user.is_admin:
        return HttpResponseForbidden("You don't have permission to add updates to this campaign")
    
    if request.method == 'POST':
        form = UpdateForm(request.POST)
        if form.is_valid():
            update = form.save(commit=False)
            update.campaign = campaign
            update.save()
            
            messages.success(request, 'Your update has been added to the campaign.')
            return redirect('campaigns:detail', campaign_id=campaign.id)
    else:
        form = UpdateForm()
    
    return render(request, 'add_update.html', {
        'form': form,
        'campaign': campaign,
        'title': f'Add Update to {campaign.title}'
    })

@login_required
def admin_campaign_list(request):
    """Admin view for managing campaigns"""
    # Only admins can access
    if not request.user.is_admin:
        return HttpResponseForbidden("Admin access required")
    
    # Get pending campaigns
    pending_campaigns = Campaign.objects.filter(is_approved=False).order_by('-created_at')
    
    # Get approved campaigns
    approved_campaigns = Campaign.objects.filter(is_approved=True).order_by('-created_at')
    
    return render(request, 'admin/manage_campaigns.html', {
        'pending_campaigns': pending_campaigns,
        'approved_campaigns': approved_campaigns,
        'title': 'Manage Campaigns'
    })

@login_required
def approve_campaign(request, campaign_id):
    """Approve a campaign"""
    # Only admins can approve
    if not request.user.is_admin:
        return HttpResponseForbidden("Admin access required")
    
    campaign = get_object_or_404(Campaign, id=campaign_id)
    campaign.is_approved = True
    campaign.save()
    
    messages.success(request, f'Campaign "{campaign.title}" has been approved.')
    return redirect('campaigns:admin_list')

@login_required
def reject_campaign(request, campaign_id):
    """Reject (delete) a campaign"""
    # Only admins can reject
    if not request.user.is_admin:
        return HttpResponseForbidden("Admin access required")
    
    campaign = get_object_or_404(Campaign, id=campaign_id)
    title = campaign.title
    campaign.delete()
    
    messages.success(request, f'Campaign "{title}" has been rejected and deleted.')
    return redirect('campaigns:admin_list')
