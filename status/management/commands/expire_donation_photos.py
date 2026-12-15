from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from status.models import Donation


class Command(BaseCommand):
    help = "Delete donation photos after 24 hours while keeping donation records and amounts."

    def handle(self, *args, **options):
        cutoff = timezone.now() - timedelta(hours=24)
        expired_donations = Donation.objects.filter(created_at__lte=cutoff)

        deleted_count = 0
        for donation in expired_donations.iterator():
            if donation.photo:
                donation.photo.delete(save=True)
                deleted_count += 1
            for photo in donation.photos.all():
                photo.image.delete(save=False)
                photo.delete()
                deleted_count += 1

        self.stdout.write(self.style.SUCCESS(
            f"Deleted {deleted_count} photo(s) older than 24 hours; donation records were kept."
        ))
