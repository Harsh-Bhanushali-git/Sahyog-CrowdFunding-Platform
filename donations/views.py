from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseBadRequest, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from django.urls import reverse

from campaigns.models import Campaign
from .models import Donation
from .forms import DonationForm
from .razorpay_utils import (
    create_razorpay_order, verify_razorpay_payment, 
    generate_razorpay_checkout_data
)

@login_required
def donate(request, campaign_id):
    """Donation initiation view"""
    campaign = get_object_or_404(Campaign, id=campaign_id)
    
    # Check if campaign is approved and not ended
    if not campaign.is_approved:
        messages.error(request, "This campaign is not available for donations.")
        return redirect('campaigns:detail', campaign_id=campaign.id)
    
    if campaign.is_ended():
        messages.error(request, "This campaign has ended and is no longer accepting donations.")
        return redirect('campaigns:detail', campaign_id=campaign.id)
    
    if request.method == 'POST':
        form = DonationForm(request.POST)
        if form.is_valid():
            # Create donation object but don't save to DB yet
            donation = form.save(commit=False)
            donation.user = request.user
            donation.campaign = campaign
            donation.payment_status = 'pending'
            
            # Save to get an ID for the order
            donation.save()
            
            # Create Razorpay order
            amount = donation.amount
            receipt = f"donation_{donation.id}"
            order_id = create_razorpay_order(amount, receipt=receipt)
            
            if not order_id:
                messages.error(request, "Payment service is currently unavailable. Please try again later.")
                donation.delete()  # Remove the pending donation
                return redirect('campaigns:detail', campaign_id=campaign.id)
            
            # Update donation with order ID
            donation.order_id = order_id
            donation.save()
            
            # Generate checkout data
            checkout_data = generate_razorpay_checkout_data(
                order_id, 
                amount,
                request.user.get_full_name(),
                campaign.title,
                request.user.email
            )
            
            # Get callback URLs
            callback_url = request.build_absolute_uri(reverse('donations:verify_payment'))
            cancel_url = request.build_absolute_uri(reverse('donations:cancel_payment'))
            
            return render(request, 'payment.html', {
                'campaign': campaign,
                'donation': donation,
                'razorpay_key': settings.RAZORPAY_KEY_ID,
                'checkout_data': checkout_data,
                'callback_url': callback_url,
                'cancel_url': cancel_url,
                'title': f'Donate to {campaign.title}'
            })
    else:
        # Default amount suggestion
        initial_amount = 500.0
        form = DonationForm(initial={'amount': initial_amount})
    
    return render(request, 'donate.html', {
        'form': form,
        'campaign': campaign,
        'title': f'Donate to {campaign.title}'
    })

@csrf_exempt
def verify_payment(request):
    """Verify Razorpay payment and update donation status"""
    if request.method != 'POST':
        return HttpResponseBadRequest("Invalid request method")
    
    payment_id = request.POST.get('razorpay_payment_id')
    order_id = request.POST.get('razorpay_order_id')
    signature = request.POST.get('razorpay_signature')
    
    # Validate parameters
    if not (payment_id and order_id and signature):
        messages.error(request, "Payment verification failed: Missing parameters")
        return redirect('index')
    
    # Verify the payment
    is_valid = verify_razorpay_payment(payment_id, order_id, signature)
    
    # Find the donation record
    try:
        donation = Donation.objects.get(order_id=order_id)
    except Donation.DoesNotExist:
        messages.error(request, "Payment verification failed: Donation not found")
        return redirect('index')
    
    # Update the donation record
    if is_valid:
        donation.payment_id = payment_id
        donation.payment_status = 'completed'
        donation.payment_method = 'razorpay'
        donation.save()
        
        messages.success(
            request, 
            f"Thank you! Your donation of ₹{donation.amount:.2f} to {donation.campaign.title} was successful."
        )
        return redirect('campaigns:detail', campaign_id=donation.campaign.id)
    else:
        donation.payment_status = 'failed'
        donation.save()
        
        messages.error(request, "Payment verification failed. Please try again or contact support.")
        return redirect('campaigns:detail', campaign_id=donation.campaign.id)

def cancel_payment(request):
    """Handle cancelled payment"""
    order_id = request.GET.get('order_id')
    
    if order_id:
        try:
            donation = Donation.objects.get(order_id=order_id)
            donation.payment_status = 'failed'
            donation.save()
            
            messages.warning(request, "Your donation was cancelled. No payment was processed.")
            return redirect('campaigns:detail', campaign_id=donation.campaign.id)
        except Donation.DoesNotExist:
            pass
    
    messages.warning(request, "Payment cancelled.")
    return redirect('index')
