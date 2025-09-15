from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.conf import settings
from django.db.models import Count, Sum, Q, Case, When, DecimalField
from django.db.models.functions import TruncMonth
from django.utils import timezone
from datetime import datetime, timedelta
from twilio.rest import Client
from .models import Service, Booking, Gallery, Contact, User
from .forms import BookingForm, ContactForm
from .decorators import admin_required
from decimal import Decimal
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.backends import ModelBackend
import razorpay
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags

def home(request):
    services = Service.objects.all()[:6]
    gallery = Gallery.objects.all()[:6]
    return render(request, 'events/home.html', {
        'services': services,
        'gallery': gallery
    })

def about(request):
    return render(request, 'events/about.html')

def gallery(request):
    gallery_items = Gallery.objects.all()
    paginator = Paginator(gallery_items, 9)
    page = request.GET.get('page')
    gallery_items = paginator.get_page(page)
    return render(request, 'events/gallery.html', {'gallery_items': gallery_items})

def services(request):
    category = request.GET.get('category', '')
    if category:
        services_list = Service.objects.filter(category=category)
    else:
        services_list = Service.objects.all()
    
    categories = Service.CATEGORY_CHOICES
    context = {
        'services': services_list,
        'categories': categories,
        'selected_category': category,
    }
    return render(request, 'events/services.html', context)

def service_detail(request, service_id):
    """
    View to show details of a specific service
    """
    service = get_object_or_404(Service, id=service_id)
    return render(request, 'events/service_detail.html', {'service': service})

def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            try:
                contact = form.save()
                messages.success(request, 'Your message has been sent successfully! We will get back to you soon.')
                return redirect('contact')
            except Exception as e:
                messages.error(request, 'An error occurred while sending your message. Please try again.')
                return render(request, 'events/contact.html', {'form': form})
        else:
            messages.error(request, 'Please correct the errors below.')
            return render(request, 'events/contact.html', {'form': form})
    else:
        form = ContactForm()
    return render(request, 'events/contact.html', {'form': form})

@login_required
def book_service(request, service_id):
    service = get_object_or_404(Service, id=service_id)
    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.service = service
            booking.total_price = service.price  # Use service price directly
            booking.save()

            # Send SMS confirmation using Twilio
            try:
                client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
                message = client.messages.create(
                    body=f"Your booking for {service.name} has been confirmed! Event Date: {booking.event_date}, Time: {booking.event_time}",
                    from_=settings.TWILIO_PHONE_NUMBER,
                    to=booking.phone_number
                )
            except Exception as e:
                messages.warning(request, 'Booking confirmed but SMS could not be sent.')

            messages.success(request, 'Your booking has been confirmed!')
            return redirect('booking_confirmation', booking_id=booking.id)
    else:
        form = BookingForm()
    return render(request, 'events/book_service.html', {
        'form': form,
        'service': service
    })

@login_required
def booking_confirmation(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    return render(request, 'events/booking_confirmation.html', {'booking': booking})

@login_required
def booking(request, service_id):
    """
    View to create a new booking for a service
    """
    service = get_object_or_404(Service, id=service_id)
    
    if request.method == 'POST':
        # Get form data
        event_date = request.POST.get('event_date')
        event_time = request.POST.get('event_time')
        number_of_guests = request.POST.get('number_of_guests')
        phone_number = request.POST.get('phone_number')
        location = request.POST.get('location')
        
        # Validate the data
        if not all([event_date, event_time, number_of_guests, phone_number, location]):
            messages.error(request, "All fields are required.")
            return render(request, 'events/booking_form.html', {'service': service, 'today': timezone.now().date()})
        
        try:
            # Validate event date
            event_date = datetime.strptime(event_date, '%Y-%m-%d').date()
            today = timezone.now().date()
            if event_date <= today:
                messages.error(request, "Event date must be at least one day in advance")
                return render(request, 'events/booking_form.html', {'service': service, 'today': timezone.now().date()})
            
            # Use service price directly instead of multiplying by guests
            total_price = service.price
            
            # Create the booking
            booking = Booking.objects.create(
                user=request.user,
                service=service,
                event_date=event_date,
                event_time=event_time,
                number_of_guests=int(number_of_guests),
                total_price=total_price,
                phone_number=phone_number,
                location=location,
                status='pending',
                payment_status='pending'
            )
            
            messages.success(request, "Your booking has been created and is pending admin confirmation. You will be able to make payment once it's confirmed.")
            return redirect('booking_detail', booking_id=booking.id)
            
        except Exception as e:
            messages.error(request, f"Booking failed: {str(e)}")
            return render(request, 'events/booking_form.html', {'service': service, 'today': timezone.now().date()})
    
    return render(request, 'events/booking_form.html', {'service': service, 'today': timezone.now().date()})

@login_required
def my_bookings(request):
    """
    View to show a user's bookings
    """
    bookings = Booking.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'events/my_bookings.html', {'bookings': bookings})

@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    if booking.status == 'pending':
        booking.status = 'cancelled'
        booking.save()
        messages.success(request, 'Your booking has been cancelled.')
    return redirect('my_bookings')

@admin_required
def admin_dashboard(request):
    # Get statistics
    total_bookings = Booking.objects.count()
    total_revenue = Booking.objects.filter(status='confirmed').aggregate(total=Sum('total_price'))['total'] or 0
    total_services = Service.objects.count()
    total_users = User.objects.filter(is_staff=False).count()  # Exclude admin/staff

    # Get recent bookings
    recent_bookings = Booking.objects.select_related('user', 'service').order_by('-created_at')[:5]

    # Get upcoming events
    upcoming_events = Booking.objects.filter(
        event_date__gte=timezone.now().date(),
        status='confirmed'
    ).select_related('user', 'service').order_by('event_date')[:5]

    # Get monthly revenue data
    monthly_revenue = Booking.objects.filter(
        status='confirmed',
        created_at__year=timezone.now().year
    ).annotate(
        month=TruncMonth('created_at')
    ).values('month').annotate(
        total=Sum('total_price')
    ).order_by('month')

    context = {
        'total_bookings': total_bookings,
        'total_revenue': total_revenue,
        'total_services': total_services,
        'total_users': total_users,
        'recent_bookings': recent_bookings,
        'upcoming_events': upcoming_events,
        'monthly_revenue': list(monthly_revenue),
    }
    
    return render(request, 'admin/dashboard.html', context)

def send_booking_email(booking, is_confirmed=True):
    """
    Send booking confirmation/rejection email to user
    """
    subject = f"Booking {'Confirmed' if is_confirmed else 'Cancelled'} - Reet Events"
    
    # Prepare email context
    context = {
        'booking': booking,
        'is_confirmed': is_confirmed,
        'user_name': booking.user.get_full_name() or booking.user.username,
    }
    
    # Render email template
    try:
        html_message = render_to_string('events/email/booking_notification.html', context)
        plain_message = strip_tags(html_message)
        
        print(f"Attempting to send email to: {booking.user.email}")
        print(f"From email: {settings.DEFAULT_FROM_EMAIL}")
        print(f"Subject: {subject}")
        
        # Send email
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[booking.user.email],
            html_message=html_message,
            fail_silently=False,
        )
        print("Email sent successfully!")
        return True
    except Exception as e:
        print(f"Email sending failed with error: {str(e)}")
        print(f"Error type: {type(e).__name__}")
        import traceback
        print(f"Full traceback: {traceback.format_exc()}")
        return False

@admin_required
def admin_bookings(request):
    if request.method == 'POST':
        booking_id = request.POST.get('booking_id')
        action = request.POST.get('action')
        booking = get_object_or_404(Booking, id=booking_id)
        
        if action == 'confirm':
            booking.status = 'confirmed'
            booking.save()
            
            # Send confirmation SMS
            try:
                client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
                message = client.messages.create(
                    body=f"Your booking for {booking.service.name} has been confirmed! Event Date: {booking.event_date}, Time: {booking.event_time}",
                    from_=settings.TWILIO_PHONE_NUMBER,
                    to=booking.phone_number
                )
            except Exception as e:
                pass  # Silently handle SMS failure
            
            # Send confirmation email
            send_booking_email(booking, is_confirmed=True)
            
            messages.success(request, 'Booking confirmed.')
        
        elif action == 'cancel':
            booking.status = 'cancelled'
            booking.save()
            
            # Send cancellation email
            send_booking_email(booking, is_confirmed=False)
            
            messages.success(request, 'Booking cancelled successfully.')
        
        elif action == 'unconfirm':
            booking.status = 'pending'
            # If payment was made, don't change payment status
            if not booking.is_paid():
                booking.payment_status = 'pending'
            booking.save()
            messages.success(request, 'Booking status changed to pending.')
        
        return redirect('admin_bookings')

    bookings = Booking.objects.select_related('user', 'service').order_by('-created_at')
    paginator = Paginator(bookings, 10)
    page = request.GET.get('page')
    bookings = paginator.get_page(page)
    return render(request, 'admin/bookings.html', {'bookings': bookings})

@admin_required
def admin_services(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        service_id = request.POST.get('service_id')
        
        if action == 'delete':
            service = get_object_or_404(Service, id=service_id)
            service.delete()
            messages.success(request, 'Service deleted successfully.')
            return redirect('admin_services')
        
        elif action == 'add' or action == 'update':
            service_id = request.POST.get('service_id')
            name = request.POST.get('name')
            description = request.POST.get('description')
            price = request.POST.get('price')
            category = request.POST.get('category')
            image = request.FILES.get('image')
            
            if action == 'add':
                service = Service.objects.create(
                    name=name,
                    description=description,
                    price=price,
                    category=category,
                    image=image
                )
                messages.success(request, 'Service added successfully.')
            else:
                service = get_object_or_404(Service, id=service_id)
                service.name = name
                service.description = description
                service.price = price
                service.category = category
                if image:
                    service.image = image
                service.save()
                messages.success(request, 'Service updated successfully.')
            
            return redirect('admin_services')

    services = Service.objects.annotate(booking_count=Count('booking')).order_by('-created_at')
    categories = Service.CATEGORY_CHOICES
    
    paginator = Paginator(services, 10)
    page = request.GET.get('page')
    services = paginator.get_page(page)
    
    return render(request, 'admin/services.html', {
        'services': services,
        'categories': categories
    })

@admin_required
def admin_users(request):
    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        action = request.POST.get('action')
        
        if action == 'delete' and user_id:
            try:
                user = User.objects.get(id=user_id)
                if user != request.user:  # Prevent admin from deleting themselves
                    user.delete()
                    messages.success(request, f'User {user.username} deleted successfully.')
                else:
                    messages.error(request, 'You cannot delete your own account.')
            except User.DoesNotExist:
                messages.error(request, 'User not found.')
            return redirect('admin_users')
    
    search_query = request.GET.get('search', '')
    spending_filter = request.GET.get('spending', '')
    bookings_filter = request.GET.get('bookings', '')
    
    # Get all users with booking annotations and exclude staff members
    users = User.objects.filter(is_staff=False).annotate(
        booking_count=Count('booking'),
        total_spent=Sum(
            Case(
                When(booking__status='confirmed', then='booking__total_price'),
                default=0,
                output_field=DecimalField()
            )
        )
    ).order_by('-date_joined')
    
    # Apply search filter if provided
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) | 
            Q(email__icontains=search_query) | 
            Q(first_name__icontains=search_query) | 
            Q(last_name__icontains=search_query) |
            Q(booking__phone_number__icontains=search_query)
        ).distinct()
    
    # Apply spending filter if provided
    if spending_filter:
        if spending_filter == 'high':
            users = users.filter(total_spent__gte=10000)
        elif spending_filter == 'medium':
            users = users.filter(total_spent__gte=5000, total_spent__lt=10000)
        elif spending_filter == 'low':
            users = users.filter(total_spent__gt=0, total_spent__lt=5000)
    
    # Apply bookings filter if provided
    if bookings_filter:
        if bookings_filter == 'yes':
            users = users.filter(booking_count__gt=0)
        elif bookings_filter == 'no':
            users = users.filter(booking_count=0)
    
    paginator = Paginator(users, 10)
    page = request.GET.get('page')
    users = paginator.get_page(page)
    
    return render(request, 'admin/users.html', {'users': users})

@admin_required
def admin_contacts(request):
    if request.method == 'POST':
        contact_id = request.POST.get('contact_id')
        action = request.POST.get('action')
        contact = get_object_or_404(Contact, id=contact_id)
        
        if action == 'mark_read':
            contact.is_read = True
            contact.save()
            messages.success(request, 'Message marked as read.')
        elif action == 'mark_unread':
            contact.is_read = False
            contact.save()
            messages.success(request, 'Message marked as unread.')
        elif action == 'delete':
            contact.delete()
            messages.success(request, 'Message deleted successfully.')
        
        return redirect('admin_contacts')
    
    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')
    
    contacts = Contact.objects.all().order_by('-created_at')
    
    if search_query:
        contacts = contacts.filter(
            Q(name__icontains=search_query) | 
            Q(email__icontains=search_query) | 
            Q(message__icontains=search_query) |
            Q(phone__icontains=search_query)
        )
    
    if status_filter:
        if status_filter == 'read':
            contacts = contacts.filter(is_read=True)
        elif status_filter == 'unread':
            contacts = contacts.filter(is_read=False)
    
    paginator = Paginator(contacts, 10)
    page = request.GET.get('page')
    contacts = paginator.get_page(page)
    
    return render(request, 'admin/contacts.html', {'contacts': contacts})

def admin_login(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('admin_dashboard')
        else:
            messages.error(request, 'You do not have admin privileges.')
            return redirect('home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None and user.is_staff:
            login(request, user)
            return redirect('admin_dashboard')
        else:
            messages.error(request, 'Invalid credentials or not an admin user.')
    
    return render(request, 'admin/login.html')

def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        username = request.POST.get('login')
        password = request.POST.get('password')
        remember = request.POST.get('remember', False)
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            
            if not remember:
                request.session.set_expiry(0)
                
            next_url = request.GET.get('next', 'home')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'account/login.html')

@login_required
@staff_member_required
def admin_gallery(request):
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'add':
            title = request.POST.get('title')
            description = request.POST.get('description')
            category = request.POST.get('category')
            image = request.FILES.get('image')
            
            if title and image:
                Gallery.objects.create(
                    title=title,
                    description=description,
                    category=category,
                    image=image
                )
                messages.success(request, 'Photo added successfully!')
            else:
                messages.error(request, 'Title and image are required.')
                
        elif action == 'update':
            gallery_id = request.POST.get('gallery_id')
            title = request.POST.get('title')
            description = request.POST.get('description')
            category = request.POST.get('category')
            image = request.FILES.get('image')
            
            try:
                gallery_item = Gallery.objects.get(pk=gallery_id)
                gallery_item.title = title
                gallery_item.description = description
                gallery_item.category = category
                
                if image:
                    gallery_item.image = image
                    
                gallery_item.save()
                messages.success(request, 'Photo updated successfully!')
            except Gallery.DoesNotExist:
                messages.error(request, 'Gallery item not found.')
                
        elif action == 'delete':
            gallery_id = request.POST.get('gallery_id')
            
            try:
                gallery_item = Gallery.objects.get(pk=gallery_id)
                gallery_item.delete()
                messages.success(request, 'Photo deleted successfully!')
            except Gallery.DoesNotExist:
                messages.error(request, 'Gallery item not found.')
    
    # Get search and filter parameters
    search_query = request.GET.get('search', '')
    category_filter = request.GET.get('category', '')
    
    # Filter gallery items
    gallery_items = Gallery.objects.all().order_by('-id')
    
    if search_query:
        gallery_items = gallery_items.filter(
            Q(title__icontains=search_query) | 
            Q(description__icontains=search_query)
        )
    
    if category_filter:
        gallery_items = gallery_items.filter(category=category_filter)
    
    # Use the predefined choices from the model
    categories = Gallery.CATEGORY_CHOICES
    
    # Pagination
    paginator = Paginator(gallery_items, 12)  # 12 items per page
    page = request.GET.get('page')
    try:
        gallery_items = paginator.page(page)
    except PageNotAnInteger:
        gallery_items = paginator.page(1)
    except EmptyPage:
        gallery_items = paginator.page(paginator.num_pages)
    
    context = {
        'gallery_items': gallery_items,
        'categories': categories,
        'search_query': search_query,
        'category_filter': category_filter
    }
    
    return render(request, 'admin/gallery.html', context)

def initiate_payment(request, booking_id):
    """
    Demo payment gateway that doesn't require actual Razorpay credentials
    """
    try:
        booking = get_object_or_404(Booking, id=booking_id, user=request.user)
        
        # Check if booking is confirmed by admin
        if booking.status != 'confirmed':
            messages.error(request, "Payment cannot be initiated until the booking is confirmed by admin.")
            return redirect('booking_detail', booking_id=booking.id)
        
        # Check if payment is already made
        if booking.payment_status == 'paid':
            messages.info(request, "Payment has already been completed for this booking.")
            return redirect('booking_detail', booking_id=booking.id)
        
        # Generate a demo order ID
        order_id = f"demo_order_{booking.id}_{int(timezone.now().timestamp())}"
        
        # Save order id to booking
        booking.payment_order_id = order_id
        booking.save()
        
        # Prepare payment data for demo payment form
        payment_details = {
            'amount': int(booking.total_price),
            'currency': 'INR',
            'name': 'Reet Events',
            'description': f'Payment for {booking.service.name}',
            'order_id': order_id,
            'booking_id': booking.id,
            'customer_name': request.user.get_full_name() or request.user.username,
            'email': request.user.email,
            'phone': booking.phone_number
        }
        
        return render(request, 'events/demo_payment.html', {
            'booking': booking,
            'payment_details': payment_details
        })
            
    except Exception as e:
        messages.error(request, f"Payment initiation failed: {str(e)}")
        return redirect('my_bookings')

@csrf_exempt
def payment_callback(request):
    """
    Handle demo payment callback
    """
    if request.method == 'POST':
        try:
            # Get payment data from the form
            order_id = request.POST.get('order_id', '')
            card_number = request.POST.get('card_number', '')
            card_expiry = request.POST.get('card_expiry', '')
            card_cvv = request.POST.get('card_cvv', '')
            
            # Simple validation
            if not all([order_id, card_number, card_expiry, card_cvv]):
                messages.error(request, "Please fill in all payment details")
                return redirect('my_bookings')
            
            if len(card_number.replace(' ', '')) != 16:
                messages.error(request, "Card number must be 16 digits")
                return redirect('my_bookings')
                
            # Get booking
            try:
                booking = Booking.objects.get(payment_order_id=order_id)
            except Booking.DoesNotExist:
                messages.error(request, f"Booking not found for order ID: {order_id}")
                return redirect('my_bookings')
            
            # Verify booking is confirmed by admin
            if booking.status != 'confirmed':
                messages.error(request, "Payment cannot be processed until the booking is confirmed by admin.")
                return redirect('booking_detail', booking_id=booking.id)
            
            # For demo: all payments with correct format are successful
            # Update booking status
            booking.payment_status = 'paid'
            booking.payment_id = f"demo_payment_{timezone.now().strftime('%Y%m%d%H%M%S')}"
            booking.payment_date = timezone.now()
            booking.save()
            
            # Send confirmation message
            send_booking_confirmation(booking)
            
            messages.success(request, "Your payment was successful!")
            return redirect('booking_detail', booking_id=booking.id)
                
        except Exception as e:
            messages.error(request, f"Payment verification failed: {str(e)}")
            return redirect('my_bookings')
    
    return redirect('home')

def send_booking_confirmation(booking):
    """
    Send booking confirmation message via Twilio
    """
    try:
        if settings.TWILIO_ACCOUNT_SID and settings.TWILIO_AUTH_TOKEN and settings.TWILIO_PHONE_NUMBER:
            client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
            message = client.messages.create(
                body=f"Your booking for {booking.service.name} on {booking.event_date} has been confirmed. Thank you for choosing Reet Events!",
                from_=settings.TWILIO_PHONE_NUMBER,
                to=booking.phone_number
            )
            return True
    except Exception as e:
        print(f"SMS sending failed: {str(e)}")
    return False

def booking_detail(request, booking_id):
    """
    View to show detailed information about a booking
    """
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    return render(request, 'events/booking_detail.html', {'booking': booking})

@admin_required
def admin_reset_password(request):
    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        new_password = request.POST.get('new_password')
        
        try:
            user = User.objects.get(id=user_id)
            
            # Don't allow resetting admin passwords
            if user.is_staff:
                messages.error(request, "Cannot reset admin user passwords.")
                return redirect('admin_users')
            
            # Set the new password
            user.set_password(new_password)
            user.save()
            
            messages.success(request, f"Password has been reset for user {user.username}")
        except User.DoesNotExist:
            messages.error(request, "User not found.")
        except Exception as e:
            messages.error(request, f"Error resetting password: {str(e)}")
    
    return redirect('admin_users') 