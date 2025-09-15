from django.urls import path, include
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('services/', views.services, name='services'),
    path('services/<int:service_id>/', views.service_detail, name='service_detail'),
    path('book-service/<int:service_id>/', views.booking, name='booking'),
    path('booking-confirmation/<int:booking_id>/', views.booking_detail, name='booking_detail'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('cancel-booking/<int:booking_id>/', views.cancel_booking, name='cancel_booking'),
    path('gallery/', views.gallery, name='gallery'),
    path('contact/', views.contact, name='contact'),
    path('login/', views.login_view, name='account_login'),
    
    # Custom Admin URLs
    path('dashboard/login/', views.admin_login, name='admin_login'),
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/bookings/', views.admin_bookings, name='admin_bookings'),
    path('dashboard/services/', views.admin_services, name='admin_services'),
    path('dashboard/users/', views.admin_users, name='admin_users'),
    path('dashboard/contacts/', views.admin_contacts, name='admin_contacts'),
    path('dashboard/gallery/', views.admin_gallery, name='admin_gallery'),
    
    # Payment URLs
    path('payment/<int:booking_id>/', views.initiate_payment, name='initiate_payment'),
    path('payment/callback/', views.payment_callback, name='payment_callback'),
] 