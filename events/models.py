from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
class Service(models.Model):
    CATEGORY_CHOICES = [
        ('wedding', 'Wedding'),
        ('engagement', 'Engagement'),
        ('mehendi', 'Mehendi'),
        ('haldi', 'Haldi'),
        ('birthday', 'Birthday Party'),
        ('anniversary', 'Anniversary'),
        ('baby_shower', 'Baby Shower'),
        ('corporate', 'Corporate Event'),
        ('other', 'Other'),
    ]
    
    name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(decimal_places=2, max_digits=10)
    image = models.ImageField(upload_to='services/', blank=True, null=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='other')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    def has_image(self):
        return bool(self.image and self.image.name)

    def get_image_url(self):
        try:
            if self.image and hasattr(self.image, 'url'):
                return self.image.url
        except ValueError:
            pass
        
        # Return default image based on service type
        if 'wedding' in self.name.lower():
            return 'https://tiimg.tistatic.com/fp/1/007/392/mandap-decoration-rental-event-management-service--575.jpg'
        elif 'birthday' in self.name.lower():
            return 'https://5.imimg.com/data5/SELLER/Default/2022/7/IM/OY/GV/152884076/baby-shower-decoration-package-in-pune-11--500x500.jpeg'
        else:
            return 'https://5.imimg.com/data5/SELLER/Default/2023/3/292244325/QR/VO/NG/185665510/corporate-event-management-500x500.jpg'

    class Meta:
        ordering = ['-created_at']

class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
    ]
    
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    service = models.ForeignKey(Service, on_delete=models.CASCADE)
    event_date = models.DateField()
    event_time = models.TimeField()
    number_of_guests = models.IntegerField()
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    phone_number = models.CharField(max_length=15)
    location = models.CharField(max_length=255, help_text="Event venue address", default="Not specified")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Payment fields
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    payment_id = models.CharField(max_length=100, blank=True, null=True)
    payment_order_id = models.CharField(max_length=100, blank=True, null=True)
    payment_date = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username}'s booking for {self.service.name}"
        
    def is_paid(self):
        return self.payment_status == 'paid'

    class Meta:
        ordering = ['-created_at']

class Gallery(models.Model):
    CATEGORY_CHOICES = [
        ('wedding', 'Wedding'),
        ('engagement', 'Engagement'),
        ('mehendi', 'Mehendi'),
        ('haldi', 'Haldi'),
        ('birthday', 'Birthday Party'),
        ('anniversary', 'Anniversary'),
        ('baby_shower', 'Baby Shower'),
        ('corporate', 'Corporate Event'),
        ('other', 'Other'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField()
    image = models.ImageField(upload_to='gallery/')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='other')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-created_at']

class Contact(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} - {self.subject}"

    class Meta:
        ordering = ['-created_at'] 