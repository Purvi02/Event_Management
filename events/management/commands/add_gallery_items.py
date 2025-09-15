from django.core.management.base import BaseCommand
from events.models import Gallery
from django.utils import timezone

class Command(BaseCommand):
    help = 'Adds sample gallery items to the database'

    def handle(self, *args, **kwargs):
        sample_items = [
            # Wedding Events
            {
                'title': 'Elegant Wedding Ceremony',
                'description': 'A beautiful wedding ceremony with floral decorations and elegant lighting.',
                'category': 'wedding',
                'image': 'gallery/wedding1.jpg'
            },
            {
                'title': 'Luxury Wedding Reception',
                'description': 'Grand wedding reception with stunning centerpieces and lighting.',
                'category': 'wedding',
                'image': 'gallery/wedding2.jpg'
            },
            # Engagement Events
            {
                'title': 'Garden Engagement',
                'description': 'Beautiful outdoor engagement ceremony with romantic decor.',
                'category': 'engagement',
                'image': 'gallery/engagement1.jpg'
            },
            {
                'title': 'Rooftop Engagement Party',
                'description': 'Elegant evening engagement celebration under the stars.',
                'category': 'engagement',
                'image': 'gallery/engagement2.jpg'
            },
            # Mehendi Events
            {
                'title': 'Traditional Mehendi Ceremony',
                'description': 'Colorful mehendi celebration with traditional decor and activities.',
                'category': 'mehendi',
                'image': 'gallery/mehendi1.jpg'
            },
            {
                'title': 'Modern Mehendi Party',
                'description': 'Contemporary mehendi event with fusion decor and entertainment.',
                'category': 'mehendi',
                'image': 'gallery/mehendi2.jpg'
            },
            # Haldi Events
            {
                'title': 'Family Haldi Ceremony',
                'description': 'Intimate haldi celebration with family and close friends.',
                'category': 'haldi',
                'image': 'gallery/haldi1.jpg'
            },
            {
                'title': 'Traditional Haldi Event',
                'description': 'Traditional haldi ceremony with yellow themed decorations.',
                'category': 'haldi',
                'image': 'gallery/haldi2.jpg'
            },
            # Birthday Events
            {
                'title': 'Kids Theme Party',
                'description': 'Fun-filled kids birthday party with themed decorations.',
                'category': 'birthday',
                'image': 'gallery/birthday1.jpg'
            },
            {
                'title': 'Sweet Sixteen Celebration',
                'description': 'Elegant sweet sixteen party with modern decor.',
                'category': 'birthday',
                'image': 'gallery/birthday2.jpg'
            },
            # Anniversary Events
            {
                'title': 'Silver Anniversary',
                'description': '25th wedding anniversary celebration with elegant decor.',
                'category': 'anniversary',
                'image': 'gallery/anniversary1.jpg'
            },
            {
                'title': 'Golden Anniversary Party',
                'description': '50th anniversary celebration with family and friends.',
                'category': 'anniversary',
                'image': 'gallery/anniversary2.jpg'
            },
            # Baby Shower Events
            {
                'title': 'Garden Baby Shower',
                'description': 'Beautiful outdoor baby shower with pastel decorations.',
                'category': 'baby_shower',
                'image': 'gallery/babyshower1.jpg'
            },
            {
                'title': 'Modern Baby Shower',
                'description': 'Contemporary baby shower with gender reveal activities.',
                'category': 'baby_shower',
                'image': 'gallery/babyshower2.jpg'
            },
            # Corporate Events
            {
                'title': 'Annual Conference',
                'description': 'Professional conference setup with modern amenities.',
                'category': 'corporate',
                'image': 'gallery/corporate1.jpg'
            },
            {
                'title': 'Product Launch Event',
                'description': 'Innovative product launch with interactive displays.',
                'category': 'corporate',
                'image': 'gallery/corporate2.jpg'
            }
        ]

        # Clear existing gallery items
        Gallery.objects.all().delete()
        self.stdout.write(self.style.SUCCESS('Cleared existing gallery items'))

        for item in sample_items:
            Gallery.objects.create(
                title=item['title'],
                description=item['description'],
                category=item['category'],
                image=item['image']
            )
            self.stdout.write(self.style.SUCCESS(f'Created gallery item: {item["title"]}'))

        self.stdout.write(self.style.SUCCESS('Successfully added all gallery items')) 