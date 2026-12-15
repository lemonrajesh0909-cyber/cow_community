from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.core.management import call_command
from django.urls import reverse
from django.utils import timezone

from .models import Donation, DonationPhoto


class CommunityWallExpiryTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="donor", password="test-pass")

    def test_expired_donation_is_not_rendered_on_wall(self):
        donation = Donation.objects.create(donor=self.user, amount="500", is_approved=True)
        Donation.objects.filter(pk=donation.pk).update(created_at=timezone.now() - timedelta(hours=25))

        response = self.client.get(reverse("home"))

        self.assertNotContains(response, "₹500")

    def test_recent_donation_is_rendered_on_wall(self):
        Donation.objects.create(donor=self.user, amount="500", is_approved=True)

        response = self.client.get(reverse("home"))

        self.assertContains(response, "₹500")

    def test_cleanup_command_keeps_expired_donation_record(self):
        donation = Donation.objects.create(donor=self.user, amount="500", is_approved=True)
        DonationPhoto.objects.create(donation=donation, image="donations/test.jpg")
        Donation.objects.filter(pk=donation.pk).update(created_at=timezone.now() - timedelta(hours=25))

        call_command("expire_donation_photos")

        self.assertTrue(Donation.objects.filter(pk=donation.pk).exists())
        self.assertFalse(DonationPhoto.objects.filter(donation=donation).exists())

    def test_owner_delete_keeps_donation_amount_for_admin_records(self):
        donation = Donation.objects.create(donor=self.user, amount="500", is_approved=True)
        DonationPhoto.objects.create(donation=donation, image="donations/test.jpg")
        self.client.force_login(self.user)

        response = self.client.post(reverse("delete_donation", args=[donation.pk]))

        self.assertRedirects(response, reverse("home"))
        donation.refresh_from_db()
        self.assertTrue(donation.is_hidden)
        self.assertTrue(Donation.objects.filter(pk=donation.pk, amount="500").exists())
        self.assertFalse(DonationPhoto.objects.filter(donation=donation).exists())

        superuser = get_user_model().objects.create_superuser(username="admin", password="test-pass", email="admin@example.com")
        self.client.force_login(superuser)
        response = self.client.get(reverse("home"))
        self.assertContains(response, "₹500.00")

    def test_daily_totals_are_visible_only_to_superuser(self):
        superuser = get_user_model().objects.create_superuser(username="admin", password="test-pass", email="admin@example.com")
        Donation.objects.create(donor=self.user, amount="500", is_approved=True)

        anonymous_response = self.client.get(reverse("home"))
        self.client.force_login(superuser)
        superuser_response = self.client.get(reverse("home"))

        self.assertNotContains(anonymous_response, "Donation totals")
        self.assertContains(superuser_response, "Donation totals")
        self.assertContains(superuser_response, "Person-wise total")
        self.assertContains(superuser_response, "Day-wise total")
        self.assertContains(superuser_response, "₹500.00")
